import asyncio
import logging
import os
from collections import defaultdict
from dotenv import load_dotenv

load_dotenv()

from scraper import harvest
from nlp import score
from coingecko import get_market_data, CASHTAG_TO_ID
from supabase_client import push_row

logger = logging.getLogger(__name__)
SCRAPE_INTERVAL = int(os.getenv("SCRAPE_INTERVAL_SECONDS", "60"))


async def run_cycle() -> dict[str, dict]:
    """
    One full harvest → NLP → market-sync → push cycle.
    Returns the aggregated payload (useful for /api/trigger response).
    """
    raw = harvest()
    if not raw:
        logger.info("No items harvested this cycle.")
        return {}

    # Aggregate impact scores per cashtag
    scores_by_tag: dict[str, list[float]] = defaultdict(list)
    for item in raw:
        s = score(item["text"], item["upvotes"])
        scores_by_tag[item["cashtag"]].append(s)

    # Average impact score per cashtag
    aggregated: dict[str, float] = {
        tag: round(sum(vals) / len(vals), 4)
        for tag, vals in scores_by_tag.items()
    }

    # Fetch market data – best-effort, doesn't block NLP push on failure
    market = await get_market_data(list(aggregated.keys()))

    payload: dict[str, dict] = {}
    for tag, impact in aggregated.items():
        mkt = market.get(tag, {})
        price = mkt.get("price")
        vol = mkt.get("volume_24h")

        push_row(tag, impact, price, vol)

        payload[tag] = {
            "cashtag": tag,
            "impact_score": impact,
            "price": price,
            "volume_24h": vol,
        }
        logger.info(f"  {tag}: impact={impact:.4f} | price={price} | vol={vol}")

    return payload


async def loop():
    """Runs the harvest cycle on a fixed interval forever."""
    logger.info(f"Worker started. Cycle every {SCRAPE_INTERVAL}s.")
    while True:
        try:
            await run_cycle()
        except Exception as e:
            logger.error(f"Worker cycle failed unexpectedly: {e}")
        await asyncio.sleep(SCRAPE_INTERVAL)

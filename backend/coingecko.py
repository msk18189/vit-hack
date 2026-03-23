import httpx
import logging

logger = logging.getLogger(__name__)

COINGECKO_BASE = "https://api.coingecko.com/api/v3"

# Maps cashtag → CoinGecko coin ID
CASHTAG_TO_ID: dict[str, str] = {
    "$DOGE": "dogecoin",
    "$PEPE": "pepe",
    "$SHIB": "shiba-inu",
    "$BONK": "bonk",
    "$WIF": "dogwifcoin",
    "$FLOKI": "floki",
}


async def get_market_data(cashtags: list[str]) -> dict[str, dict]:
    """
    Fetches price and 24h volume for a list of cashtags.
    Returns {cashtag: {price, volume_24h}} – missing coins return None values.
    On total failure returns an empty dict so caller can still push NLP data.
    """
    coin_ids = [CASHTAG_TO_ID[tag] for tag in cashtags if tag in CASHTAG_TO_ID]
    if not coin_ids:
        return {}

    result: dict[str, dict] = {}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{COINGECKO_BASE}/simple/price",
                params={
                    "ids": ",".join(coin_ids),
                    "vs_currencies": "usd",
                    "include_24hr_vol": "true",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        # Invert the map for easy lookup
        id_to_tag = {v: k for k, v in CASHTAG_TO_ID.items()}
        for coin_id, values in data.items():
            tag = id_to_tag.get(coin_id)
            if tag:
                result[tag] = {
                    "price": values.get("usd"),
                    "volume_24h": values.get("usd_24h_vol"),
                }
    except httpx.HTTPStatusError as e:
        logger.warning(f"CoinGecko HTTP error {e.response.status_code}: {e}")
    except httpx.RequestError as e:
        logger.warning(f"CoinGecko network error: {e}")
    except Exception as e:
        logger.error(f"Unexpected CoinGecko error: {e}")

    return result

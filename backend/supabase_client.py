import os
import logging
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        url = os.getenv("SUPABASE_URL", "")
        key = os.getenv("SUPABASE_KEY", "")
        if not url or not key:
            raise EnvironmentError("SUPABASE_URL and SUPABASE_KEY must be set in .env")
        _client = create_client(url, key)
    return _client


def push_row(cashtag: str, impact_score: float, price: float | None, volume_24h: float | None) -> bool:
    """
    Inserts one row into hype_data table.
    Returns True on success, False on failure.
    """
    try:
        client = get_client()
        client.table("hype_data").insert({
            "cashtag": cashtag,
            "impact_score": impact_score,
            "price": price,
            "volume_24h": volume_24h,
        }).execute()
        return True
    except Exception as e:
        logger.error(f"Supabase insert error for {cashtag}: {e}")
        return False


def get_latest_rows(limit: int = 200) -> list[dict]:
    """Fetches most recent rows for the /api/coins endpoint."""
    try:
        client = get_client()
        resp = (
            client.table("hype_data")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return resp.data or []
    except Exception as e:
        logger.error(f"Supabase fetch error: {e}")
        return []

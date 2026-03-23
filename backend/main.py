import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from dotenv import load_dotenv
load_dotenv()

import worker
from supabase_client import get_latest_rows

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

_worker_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _worker_task
    _worker_task = asyncio.create_task(worker.loop())
    logger.info("Background harvester started.")
    yield
    if _worker_task:
        _worker_task.cancel()
        try:
            await _worker_task
        except asyncio.CancelledError:
            pass
    logger.info("Background harvester stopped.")


app = FastAPI(title="HypeSight API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok", "worker_running": _worker_task is not None and not _worker_task.done()}


@app.get("/api/coins")
async def get_coins():
    """Returns the latest 200 rows ordered by created_at desc."""
    rows = get_latest_rows(limit=200)
    return {"data": rows, "count": len(rows)}


@app.post("/api/trigger")
async def trigger():
    """Manually fires one scrape cycle. Useful for demos / testing."""
    try:
        payload = await worker.run_cycle()
        return {"status": "ok", "coins_processed": list(payload.keys()), "payload": payload}
    except Exception as e:
        logger.error(f"/api/trigger failed: {e}")
        return {"status": "error", "detail": str(e)}

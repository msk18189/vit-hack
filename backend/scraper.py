import os
import re
import logging
import praw
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

TRACKED_CASHTAGS = {"$DOGE", "$PEPE", "$SHIB", "$BONK", "$WIF", "$FLOKI"}
CASHTAG_PATTERN = re.compile(r"\$[A-Z]{2,10}", re.IGNORECASE)

_reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
    user_agent=os.getenv("REDDIT_USER_AGENT", "HypeSight/1.0"),
    ratelimit_seconds=300,
)

SUBREDDITS = "CryptoCurrency+MemeCoins"


def _extract_cashtag(text: str) -> str | None:
    """Returns the first tracked cashtag found in text, uppercased."""
    matches = CASHTAG_PATTERN.findall(text)
    for m in matches:
        tag = m.upper()
        if tag in TRACKED_CASHTAGS:
            return tag
    return None


def harvest() -> list[dict]:
    """
    Scrapes recent submissions + top-level comments from tracked subreddits.
    Returns list of {cashtag, text, upvotes}.
    """
    results: list[dict] = []
    try:
        subreddit = _reddit.subreddit(SUBREDDITS)
        for submission in subreddit.new(limit=50):
            full_text = f"{submission.title} {submission.selftext or ''}"
            tag = _extract_cashtag(full_text)
            if tag:
                results.append({
                    "cashtag": tag,
                    "text": full_text[:1000],
                    "upvotes": max(submission.score, 0),
                })

            try:
                submission.comments.replace_more(limit=0)
                for comment in submission.comments[:10]:
                    tag = _extract_cashtag(comment.body)
                    if tag:
                        results.append({
                            "cashtag": tag,
                            "text": comment.body[:500],
                            "upvotes": max(comment.score, 0),
                        })
            except Exception as e:
                logger.debug(f"Comment fetch error on {submission.id}: {e}")

    except praw.exceptions.RedditAPIException as e:
        logger.error(f"Reddit API exception: {e}")
    except Exception as e:
        logger.error(f"Scraper error: {e}")

    logger.info(f"Harvested {len(results)} items across {len(TRACKED_CASHTAGS)} cashtags")
    return results

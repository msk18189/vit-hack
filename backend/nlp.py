import math
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()


def score(text: str, upvotes: int) -> float:
    """
    Impact_Score = VADER_Compound * log(upvotes + 1)
    Range: roughly -7 to +7 in practice (compound in [-1,1], log scale dampens outliers).
    """
    compound = _analyzer.polarity_scores(text)["compound"]
    return round(compound * math.log(upvotes + 1), 4)


def batch_score(items: list[tuple[str, int]]) -> list[float]:
    """Score a list of (text, upvotes) tuples."""
    return [score(text, upvotes) for text, upvotes in items]

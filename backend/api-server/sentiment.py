"""Post-processing helpers for sentiment predictions."""

from typing import Dict, List


SARCASM_CUES = (
    "yeah right",
    "as if",
    "/s",
    "sure",
    "great job",
    "thanks a lot",
    "love that for me",
    "obviously",
    "right",
)

POSITIVE_HINTS = (
    "perfect",
    "amazing",
    "wonderful",
    "fantastic",
    "incredible",
    "great",
    "love",
    "awesome",
    "brilliant",
    "excellent",
    "game changer",
)

NEGATIVE_HINTS = (
    "worst",
    "waste",
    "broken",
    "crashing",
    "frustrating",
    "unusable",
    "disappointed",
    "hate",
    "terrible",
    "awful",
)


def _is_sarcastic(text: str) -> bool:
    """Return True when the text looks like sarcastic praise or irony.

    Rule:
    1. Detect sarcasm cue words like 'yeah right', 'as if', 'sure', '/s'.
    2. Check for positive praise words or quoted praise words ('perfect', 'amazing', 'love', etc.).
    3. If the text contains both the cue and the praise, treat it as sarcastic.
    4. Also treat contrastive irony as sarcastic when the cue appears with 'but/yet/however/though'
       and a negative word.
    """

    lowered = text.lower()
    cue_hit = any(cue in lowered for cue in SARCASM_CUES)
    positive_hit = any(hint in lowered for hint in POSITIVE_HINTS)
    negative_hit = any(hint in lowered for hint in NEGATIVE_HINTS)
    quoted_positive = ('"' in text or "'" in text) and positive_hit
    contrast_hit = any(word in lowered for word in ("but", "yet", "however", "though"))

    return (cue_hit and (positive_hit or quoted_positive)) or (
        cue_hit and contrast_hit and negative_hit
    )


def _adjust_label_and_score(comment: str, result: Dict) -> Dict:
    """Apply sarcasm heuristics and derive a final sentiment score."""

    positive = float(result.get("positive", 0.0))
    neutral = float(result.get("neutral", 0.0))
    negative = float(result.get("negative", 0.0))
    label = str(result.get("label", "neutral")).lower()

    if _is_sarcastic(comment):
        # Sarcasm override:
        # If the model sounds positive but the phrase is sarcastic, flip the polarity.
        label = "negative"
        positive, negative = negative, positive

    sentiment_score = round(positive - negative, 4)

    if label == "negative":
        sentiment_score = -abs(sentiment_score)
    elif label == "neutral":
        sentiment_score = round(sentiment_score / 2, 4)

    return {
        "label": label,
        "positivity": round(positive, 4),
        "sentiment_score": sentiment_score,
        "negative": round(negative, 4),
        "neutral": round(neutral, 4),
        "positive": round(positive, 4),
    }


def adjust_sentiment_results(comments: List[str], model_results: List[Dict]) -> List[Dict]:
    adjusted = []

    for index, (comment, result) in enumerate(zip(comments, model_results)):
        normalized = _adjust_label_and_score(comment, result)
        adjusted.append({"index": index, **normalized})

    return adjusted

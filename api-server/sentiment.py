from typing import Dict, List


SARCASM_CUES = (
    "yeah right",
    "as if",
    "/s",
    "sure",
    "great job",
    "thanks a lot",
    "love that for me",
    "wonderful",
    "amazing",
    "perfect",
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
    lowered = text.lower()
    cue_hit = any(cue in lowered for cue in SARCASM_CUES)
    negative_hit = any(hint in lowered for hint in NEGATIVE_HINTS)
    contrast_hit = ("!" in text and "but" in lowered) or ("?" in text and negative_hit)
    quote_hit = '"' in text or "'" in text
    return (cue_hit and negative_hit) or (cue_hit and contrast_hit) or (cue_hit and quote_hit and negative_hit)


def adjust_sentiment_results(comments: List[str], model_results: List[Dict]) -> List[Dict]:
    adjusted = []

    for index, (comment, result) in enumerate(zip(comments, model_results)):
        positive = float(result.get("positive", 0.0))
        neutral = float(result.get("neutral", 0.0))
        negative = float(result.get("negative", 0.0))
        label = str(result.get("label", "neutral")).lower()

        if _is_sarcastic(comment):
            if negative >= neutral:
                label = "negative"
            else:
                label = "neutral"
            positive, negative = negative, positive

        sentiment_score = round(positive - negative, 4)

        if label == "negative":
            sentiment_score = -abs(sentiment_score)
        elif label == "neutral":
            sentiment_score = round(sentiment_score / 2, 4)

        adjusted.append(
            {
                "index": index,
                "label": label,
                "positivity": round(positive, 4),
                "sentiment_score": sentiment_score,
                "negative": round(negative, 4),
                "neutral": round(neutral, 4),
                "positive": round(positive, 4),
            }
        )

    return adjusted

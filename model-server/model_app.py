from typing import List

import torch
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModelForSequenceClassification, AutoTokenizer

app = FastAPI(title="Local Sentiment Model Server")


class PredictRequest(BaseModel):
    texts: List[str]


@app.on_event("startup")
def load_model():
    global model_bundle
    model_name = "cardiffnlp/twitter-roberta-base-sentiment-latest"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    model.eval()
    model_bundle = {"tokenizer": tokenizer, "model": model}


def _predict_one(text: str) -> dict:
    tokenizer = model_bundle["tokenizer"]
    model = model_bundle["model"]

    encoded = tokenizer(text, return_tensors="pt", truncation=True, max_length=128)
    with torch.no_grad():
        logits = model(**encoded).logits[0]
        probabilities = torch.softmax(logits, dim=-1).tolist()

    id_to_label = {int(idx): str(label).lower() for idx, label in model.config.id2label.items()}
    scores = {id_to_label[idx]: float(probabilities[idx]) for idx in range(len(probabilities))}
    label = max(scores, key=scores.get)

    return {
        "label": label,
        "negative": scores.get("negative", 0.0),
        "neutral": scores.get("neutral", 0.0),
        "positive": scores.get("positive", 0.0),
        "sentiment_score": round(scores.get("positive", 0.0) - scores.get("negative", 0.0), 4),
    }


@app.post("/predict")
def predict(req: PredictRequest):
    results = []
    for index, text in enumerate(req.texts):
        prediction = _predict_one(text)
        results.append(
            {
                "index": index,
                "label": prediction["label"],
                "positivity": round(prediction["positive"], 4),
                "sentiment_score": prediction["sentiment_score"],
                "negative": round(prediction["negative"], 4),
                "neutral": round(prediction["neutral"], 4),
                "positive": round(prediction["positive"], 4),
            }
        )

    return {"model": "cardiffnlp/twitter-roberta-base-sentiment", "results": results}

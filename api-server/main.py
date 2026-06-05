import os
from typing import List

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from sentiment import adjust_sentiment_results

app = FastAPI(title="Sentiment API")
MODEL_SERVER_URL = os.getenv("MODEL_SERVER_URL", "http://model-server:9000/predict")


class CommentRequest(BaseModel):
    comments: List[str]


@app.post("/v1/sentiment")
def analyze(req: CommentRequest):
    if not req.comments:
        raise HTTPException(status_code=400, detail="comments list is empty")

    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                MODEL_SERVER_URL,
                json={"texts": req.comments},
            )
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"model server error: {exc}") from exc

    return {
        "model": data.get("model", "cardiffnlp/twitter-roberta-base-sentiment"),
        "results": adjust_sentiment_results(req.comments, data.get("results", [])),
    }


@app.get("/health")
def health():
    return {"status": "ok"}

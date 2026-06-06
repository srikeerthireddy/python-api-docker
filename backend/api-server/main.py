"""API gateway for sentiment analysis requests."""

import os
from typing import List

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from sentiment import adjust_sentiment_results

app = FastAPI(title="Sentiment API")
MODEL_SERVER_URL = os.getenv("MODEL_SERVER_URL", "http://model-server:9000/predict")
DEFAULT_MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"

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


class CommentRequest(BaseModel):
    comments: List[str]


def _fetch_model_results(comments: List[str]) -> dict:
    """Send comments to the model server and return its JSON response."""

    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(MODEL_SERVER_URL, json={"texts": comments})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"model server error: {exc}") from exc


def _build_response(comments: List[str], model_payload: dict) -> dict:
    """Normalize the model payload into the API contract."""

    return {
        "model": model_payload.get("model", DEFAULT_MODEL_NAME),
        "results": adjust_sentiment_results(comments, model_payload.get("results", [])),
    }


@app.post("/v1/sentiment")
def analyze(req: CommentRequest):
    if not req.comments:
        raise HTTPException(status_code=400, detail="comments list is empty")

    model_payload = _fetch_model_results(req.comments)
    return _build_response(req.comments, model_payload)


@app.get("/health")
def health():
    return {"status": "ok"}

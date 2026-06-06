# Sentiment Service

Three-service FastAPI project:

- `model-server`: runs `cardiffnlp/twitter-roberta-base-sentiment-latest` locally with `transformers` + `torch`.
- `api-server`: exposes `POST /v1/sentiment` and forwards comments to the model server.
- `frontend`: a small browser UI that sends comments to the API and renders the response.

## Backend flow

1. The client sends a JSON body like `{ "comments": ["..."] }` to `api-server`.
2. `api-server` validates that the list is not empty, then forwards the text array to `model-server`.
3. `model-server` loads the Hugging Face sentiment model once at startup and predicts a label plus class probabilities for each comment.
4. `api-server` applies a small sarcasm-aware adjustment layer in `sentiment.py` and returns the final normalized response.
5. `frontend` calls the API from the browser and displays each comment with its final score and label.

## What each file does

- `api-server/main.py`: request validation, upstream call to the model service, final response shaping.
- `api-server/sentiment.py`: sarcasm heuristics and score adjustment helpers.
- `model-server/model_app.py`: model loading and raw sentiment prediction.
- `docker-compose.yml`: wires the three services together and exposes only the frontend on port `3000`.
- `frontend/`: browser UI, styling, and API request logic.

## Run

```bash
docker compose up --build
```

If Docker Desktop is running, this is the simplest way to start both services.

The frontend will be available at `http://localhost:3000`, and it proxies API requests to the backend internally.

If your shell also has the legacy Compose plugin installed, this equivalent command works too:

```bash
docker-compose up --build
```

## Run locally

Start the model server first:

```powershell
python -m venv .venv-model
.\.venv-model\Scripts\Activate.ps1
pip install -r model-server/requirements.txt
pip install torch --extra-index-url https://download.pytorch.org/whl/cpu
uvicorn --app-dir model-server model_app:app --host 0.0.0.0 --port 9000
```

Then start the API server in a second terminal:

```powershell
python -m venv .venv-api
.\.venv-api\Scripts\Activate.ps1
pip install -r api-server/requirements.txt
$env:MODEL_SERVER_URL = "http://localhost:9000/predict"
uvicorn --app-dir api-server main:app --host 0.0.0.0 --port 8000
```

## Health checks

```bash
curl http://localhost:3000/
```

If you want to inspect the API directly from inside Docker, use `docker compose exec api-server curl http://localhost:8000/health`.

## Troubleshooting

If this import check succeeds:

```powershell
python -c "import sys; sys.path.insert(0,'model-server'); import model_app"
```

then `model_app.py` is loading correctly. Start the model server with:

```powershell
.\.venv-model\Scripts\Activate.ps1
uvicorn --app-dir model-server model_app:app --host 0.0.0.0 --port 9000
```

If you are running the API server locally, point it at the local model server before starting it:

```powershell
$env:MODEL_SERVER_URL = "http://localhost:9000/predict"
uvicorn --app-dir api-server main:app --host 0.0.0.0 --port 8000
```

## Request

```bash
curl 'http://localhost:8000/v1/sentiment' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "comments": [
      "Absolutely love this update, the new dashboard is a game changer!",
      "Worst customer support I've ever dealt with. Three days and no reply."
    ]
  }'
```

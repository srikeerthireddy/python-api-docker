FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN python - <<'PY'
import urllib.request

url = "https://download.pytorch.org/whl/cpu/torch-2.4.1%2Bcpu-cp311-cp311-linux_x86_64.whl"
urllib.request.urlretrieve(url, "/tmp/torch-2.4.1+cpu-cp311-cp311-linux_x86_64.whl")
PY

RUN pip install --no-cache-dir /tmp/torch-2.4.1+cpu-cp311-cp311-linux_x86_64.whl
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 9000

CMD ["uvicorn", "model_app:app", "--host", "0.0.0.0", "--port", "9000"]

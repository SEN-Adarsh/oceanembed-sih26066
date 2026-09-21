FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    OCEANEMBED_ROOT=/app

WORKDIR /app

COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY backend /app/backend
COPY Datasets/training/stats.json /app/Datasets/training/stats.json
COPY Datasets/training/masks.npz /app/Datasets/training/masks.npz
COPY Datasets/training/Y_2024.npy /app/Datasets/training/Y_2024.npy
COPY results /app/results

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]

FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LEADINGEST_MOCK=true \
    LEADINGEST_CONFIG=/app/config.example.yaml

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY leadingest ./leadingest
COPY config.example.yaml .
COPY samples ./samples

EXPOSE 8000

CMD ["uvicorn", "leadingest.api:app", "--host", "0.0.0.0", "--port", "8000"]

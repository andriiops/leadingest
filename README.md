# leadingest

Small Python toolkit that ingests leads from **CSV** or a **webhook**, normalizes fields, deduplicates by email/phone, applies simple scoring rules, then exports to **Google Sheets (MOCK)** and optionally notifies **Telegram (MOCK / optional real)**.

## Problem

Sales and ops teams receive leads from forms, ads, and CSV dumps with messy fields and duplicates. Manual cleanup and spreadsheet paste work is slow and error-prone. **leadingest** automates a repeatable ingest pipeline you can run from the CLI or as a tiny API—without requiring cloud credentials in demo/mock mode.

## Features

- CSV file ingest + FastAPI webhook (`POST /webhook/lead`)
- Normalize email, phone, name, and source
- Deduplicate by email and/or phone
- Configurable scoring rules (YAML)
- Mock Google Sheets export (local CSV stand-in) — no API keys required
- Telegram notify in mock mode (log file) or optional real send via env vars
- CLI: `python -m leadingest ingest ...`
- Docker / docker-compose for API mode

## Stack

- Python 3.13
- FastAPI + Uvicorn
- Click (CLI)
- PyYAML + pydantic
- pytest

## Architecture

```
CSV / Webhook JSON
        │
        ▼
   normalize  →  deduplicate  →  score
        │
        ├─► Sheets exporter (mock CSV file)
        └─► Telegram notifier (mock log / optional HTTP)
```

| Module | Role |
|--------|------|
| `leadingest/normalize.py` | Field cleanup |
| `leadingest/dedup.py` | Email/phone uniqueness |
| `leadingest/scoring.py` | Rule-based scores |
| `leadingest/pipeline.py` | End-to-end ingest |
| `leadingest/cli.py` | CLI |
| `leadingest/api.py` | FastAPI webhook |
| `leadingest/sheets.py` | Mock Sheets export |
| `leadingest/telegram.py` | Mock/optional Telegram |

## Run (CLI)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements-dev.txt

# copy examples
cp config.example.yaml config.yaml
cp .env.example .env

# ingest sample CSV (mock Sheets + Telegram)
python -m leadingest ingest samples/leads.csv
python -m leadingest ingest samples/leads.csv --json-out
```

## Run (Docker / API)

```bash
docker compose up --build
# health
curl http://localhost:8000/health
# webhook
curl -X POST http://localhost:8000/webhook/lead \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Dana\",\"email\":\"dana@example.com\",\"phone\":\"5550001111\",\"source\":\"website\"}"
```

Local API without Docker:

```bash
uvicorn leadingest.api:app --reload --host 0.0.0.0 --port 8000
```

## Env

See `.env.example`:

| Variable | Purpose |
|----------|---------|
| `LEADINGEST_CONFIG` | Path to YAML config |
| `LEADINGEST_MOCK` | `true` (default) skips real external APIs |
| `GOOGLE_SHEETS_*` | Reserved for real Sheets (unused in mock) |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` | Optional real Telegram when mock=false |

Scoring and export paths live in `config.example.yaml`.

## API

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Liveness |
| `POST` | `/webhook/lead` | Accept lead JSON (`name`, `email`, `phone`, `source`; email or phone required) |

## Tests

```bash
pytest -q --cov=leadingest --cov-report=term-missing
```

Coverage focuses on **normalize**, **dedup**, and **scoring**.

## Acceptance criteria

1. CLI can ingest `samples/leads.csv` and print/export results in mock mode
2. Webhook `POST /webhook/lead` accepts lead JSON
3. Dedup by email/phone works (sample CSV drops duplicate email/phone rows)
4. `pytest` passes
5. Docker runs the API (`docker compose up --build`)

## License

MIT

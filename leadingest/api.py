"""FastAPI webhook + health for lead ingestion."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from leadingest import __version__
from leadingest.config import load_config
from leadingest.pipeline import ingest_payload

app = FastAPI(title="leadingest", version=__version__, description="Lead ingestion API")


class LeadIn(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    source: str | None = "webhook"
    extra: dict[str, Any] = Field(default_factory=dict)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/webhook/lead")
def webhook_lead(body: LeadIn) -> dict[str, Any]:
    data: dict[str, Any] = {
        "name": body.name or "",
        "email": body.email or "",
        "phone": body.phone or "",
        "source": body.source or "webhook",
    }
    data.update(body.extra)
    if not data.get("email") and not data.get("phone"):
        raise HTTPException(status_code=422, detail="email or phone required")
    cfg = load_config()
    leads = ingest_payload(data, cfg, export=True, notify=True)
    return {
        "accepted": True,
        "count": len(leads),
        "leads": [lead.to_dict() for lead in leads],
        "mock": bool(cfg.get("mock", True)),
    }


def create_app() -> FastAPI:
    return app

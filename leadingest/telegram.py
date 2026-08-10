"""Telegram notify — mock log or optional real HTTP send."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from leadingest.models import Lead


def notify_telegram(
    leads: list[Lead],
    log_path: str | Path,
    *,
    mock: bool = True,
) -> Path:
    """Append a notification record. Real send only if token/chat set and mock=False."""
    out = Path(log_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "count": len(leads),
        "top": [lead.to_dict() for lead in sorted(leads, key=lambda L: L.score, reverse=True)[:5]],
        "mock": mock,
    }
    with out.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(summary) + "\n")

    if not mock:
        token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
        if token and chat_id:
            try:
                import httpx

                text = f"Leadingest: ingested {len(leads)} leads (top score {summary['top'][0]['score'] if summary['top'] else 0})"
                httpx.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": chat_id, "text": text},
                    timeout=10.0,
                )
            except Exception:
                pass
    return out

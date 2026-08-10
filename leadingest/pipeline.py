"""Ingest pipeline: CSV / dicts -> normalize -> dedup -> score -> export."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from leadingest.config import load_config
from leadingest.dedup import deduplicate
from leadingest.models import Lead
from leadingest.normalize import normalize_lead
from leadingest.scoring import apply_scores
from leadingest.sheets import export_to_sheets
from leadingest.telegram import notify_telegram


def load_csv(path: str | Path, default_source: str = "csv") -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if not any((v or "").strip() for v in row.values()):
                continue
            rows.append(dict(row))
            if "source" not in {k.lower() for k in row} and default_source:
                rows[-1].setdefault("source", default_source)
    return rows


def process_rows(
    rows: list[dict[str, Any]],
    config: dict[str, Any] | None = None,
    *,
    default_source: str = "unknown",
) -> list[Lead]:
    cfg = config or load_config()
    leads = [normalize_lead(r, default_source=default_source) for r in rows]
    dedup_cfg = cfg.get("dedup") or {}
    leads = deduplicate(
        leads,
        by_email=bool(dedup_cfg.get("by_email", True)),
        by_phone=bool(dedup_cfg.get("by_phone", True)),
    )
    apply_scores(leads, cfg.get("scoring"))
    return leads


def ingest_csv(
    path: str | Path,
    config: dict[str, Any] | None = None,
    *,
    export: bool = True,
    notify: bool = True,
) -> list[Lead]:
    cfg = config or load_config()
    rows = load_csv(path, default_source="csv")
    leads = process_rows(rows, cfg, default_source="csv")
    if export:
        export_cfg = cfg.get("export") or {}
        export_to_sheets(
            leads,
            export_cfg.get("sheets_path", "exports/leads_mock.csv"),
            mock=bool(cfg.get("mock", True)),
        )
    if notify:
        export_cfg = cfg.get("export") or {}
        notify_telegram(
            leads,
            export_cfg.get("telegram_log", "exports/telegram_mock.log"),
            mock=bool(cfg.get("mock", True)),
        )
    return leads


def ingest_payload(
    payload: dict[str, Any],
    config: dict[str, Any] | None = None,
    *,
    export: bool = True,
    notify: bool = True,
) -> list[Lead]:
    cfg = config or load_config()
    leads = process_rows([payload], cfg, default_source="webhook")
    if export:
        export_cfg = cfg.get("export") or {}
        export_to_sheets(
            leads,
            export_cfg.get("sheets_path", "exports/leads_mock.csv"),
            mock=bool(cfg.get("mock", True)),
        )
    if notify:
        export_cfg = cfg.get("export") or {}
        notify_telegram(
            leads,
            export_cfg.get("telegram_log", "exports/telegram_mock.log"),
            mock=bool(cfg.get("mock", True)),
        )
    return leads

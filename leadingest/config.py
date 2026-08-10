"""YAML + env configuration loading."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


DEFAULT_CONFIG: dict[str, Any] = {
    "mock": True,
    "dedup": {"by_email": True, "by_phone": True},
    "scoring": {
        "base": 10,
        "has_email": 20,
        "has_phone": 15,
        "has_name": 10,
        "source_bonus": {
            "website": 25,
            "referral": 30,
            "ads": 10,
            "csv": 5,
            "webhook": 5,
            "default": 0,
        },
    },
    "export": {
        "sheets_path": "exports/leads_mock.csv",
        "telegram_log": "exports/telegram_mock.log",
    },
    "api": {"host": "0.0.0.0", "port": 8000},
}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    env_path = os.getenv("LEADINGEST_CONFIG")
    candidate = Path(path or env_path or "config.yaml")
    example = Path("config.example.yaml")

    for p in (candidate, example):
        if p.is_file():
            with p.open(encoding="utf-8") as fh:
                loaded = yaml.safe_load(fh) or {}
            if isinstance(loaded, dict):
                cfg = _deep_merge(cfg, loaded)
            break

    mock_env = os.getenv("LEADINGEST_MOCK")
    if mock_env is not None:
        cfg["mock"] = mock_env.strip().lower() in {"1", "true", "yes", "on"}

    return cfg

"""Field normalization for leads."""

from __future__ import annotations

import re
from typing import Any

from leadingest.models import Lead

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
NON_DIGIT = re.compile(r"\D+")


def normalize_email(value: Any) -> str:
    if value is None:
        return ""
    email = str(value).strip().lower()
    if not email or not EMAIL_RE.match(email):
        return email if email else ""
    return email


def normalize_phone(value: Any) -> str:
    if value is None:
        return ""
    digits = NON_DIGIT.sub("", str(value))
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    return digits


def normalize_name(value: Any) -> str:
    if value is None:
        return ""
    parts = str(value).strip().split()
    return " ".join(p.capitalize() for p in parts)


def normalize_source(value: Any, default: str = "unknown") -> str:
    if value is None or str(value).strip() == "":
        return default
    return str(value).strip().lower()


def normalize_lead(data: dict[str, Any], default_source: str = "unknown") -> Lead:
    """Map arbitrary keys to a normalized Lead."""
    lower = {str(k).strip().lower(): v for k, v in data.items()}

    name = (
        lower.get("name")
        or lower.get("full_name")
        or " ".join(
            filter(
                None,
                [
                    str(lower.get("first_name") or "").strip(),
                    str(lower.get("last_name") or "").strip(),
                ],
            )
        )
        or ""
    )
    email = lower.get("email") or lower.get("e-mail") or lower.get("mail") or ""
    phone = (
        lower.get("phone")
        or lower.get("mobile")
        or lower.get("tel")
        or lower.get("telephone")
        or ""
    )
    source = lower.get("source") or lower.get("utm_source") or default_source

    return Lead(
        name=normalize_name(name),
        email=normalize_email(email),
        phone=normalize_phone(phone),
        source=normalize_source(source, default_source),
        raw=dict(data),
    )

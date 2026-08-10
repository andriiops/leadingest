"""Simple rule-based lead scoring."""

from __future__ import annotations

from typing import Any

from leadingest.models import Lead


def score_lead(lead: Lead, rules: dict[str, Any] | None = None) -> int:
    rules = rules or {}
    score = int(rules.get("base", 10))
    if lead.email:
        score += int(rules.get("has_email", 20))
    if lead.phone:
        score += int(rules.get("has_phone", 15))
    if lead.name:
        score += int(rules.get("has_name", 10))

    bonuses = rules.get("source_bonus") or {}
    source_key = (lead.source or "").lower()
    score += int(bonuses.get(source_key, bonuses.get("default", 0)))
    return score


def apply_scores(leads: list[Lead], rules: dict[str, Any] | None = None) -> list[Lead]:
    for lead in leads:
        lead.score = score_lead(lead, rules)
    return leads

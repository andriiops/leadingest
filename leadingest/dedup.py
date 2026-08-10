"""Deduplicate leads by email and/or phone."""

from __future__ import annotations

from leadingest.models import Lead


def deduplicate(
    leads: list[Lead],
    *,
    by_email: bool = True,
    by_phone: bool = True,
) -> list[Lead]:
    """Keep first occurrence; later duplicates are dropped."""
    seen_emails: set[str] = set()
    seen_phones: set[str] = set()
    unique: list[Lead] = []

    for lead in leads:
        is_dup = False
        if by_email and lead.email:
            if lead.email in seen_emails:
                is_dup = True
            else:
                seen_emails.add(lead.email)
        if by_phone and lead.phone and not is_dup:
            if lead.phone in seen_phones:
                is_dup = True
            else:
                seen_phones.add(lead.phone)
        if not is_dup:
            unique.append(lead)

    return unique

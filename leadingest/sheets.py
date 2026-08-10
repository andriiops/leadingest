"""Mock Google Sheets export (writes CSV locally)."""

from __future__ import annotations

import csv
from pathlib import Path

from leadingest.models import Lead


def export_to_sheets(leads: list[Lead], path: str | Path, *, mock: bool = True) -> Path:
    """Export leads. In mock mode writes a CSV that stands in for Sheets."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["name", "email", "phone", "source", "score"]
    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for lead in leads:
            writer.writerow(lead.to_dict())
    if not mock:
        # Real Sheets API would go here; mock avoids credentials.
        pass
    return out

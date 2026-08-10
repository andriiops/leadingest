"""CLI entrypoint for leadingest."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from leadingest import __version__
from leadingest.config import load_config
from leadingest.pipeline import ingest_csv


@click.group()
@click.version_option(__version__, prog_name="leadingest")
def cli() -> None:
    """Lead ingestion automation (normalize, dedup, score, mock export)."""


@cli.command("ingest")
@click.argument("csv_path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--config", "config_path", type=click.Path(dir_okay=False, path_type=Path), default=None)
@click.option("--no-export", is_flag=True, help="Skip Sheets/Telegram mock export.")
@click.option("--json-out", is_flag=True, help="Print results as JSON.")
def ingest_cmd(
    csv_path: Path,
    config_path: Path | None,
    no_export: bool,
    json_out: bool,
) -> None:
    """Ingest leads from a CSV file (mock Google Sheets + Telegram by default)."""
    cfg = load_config(config_path)
    leads = ingest_csv(csv_path, cfg, export=not no_export, notify=not no_export)
    if json_out:
        click.echo(json.dumps([lead.to_dict() for lead in leads], indent=2))
    else:
        click.echo(f"Ingested {len(leads)} unique lead(s) [mock={cfg.get('mock', True)}]")
        for lead in leads:
            click.echo(
                f"  score={lead.score:3d}  {lead.name or '-':20s}  {lead.email or '-':30s}  "
                f"{lead.phone or '-':15s}  src={lead.source}"
            )
        if not no_export:
            export_cfg = cfg.get("export") or {}
            click.echo(f"Sheets mock: {export_cfg.get('sheets_path')}")
            click.echo(f"Telegram mock: {export_cfg.get('telegram_log')}")


def main(argv: list[str] | None = None) -> int:
    try:
        cli.main(args=argv, prog_name="leadingest", standalone_mode=True)
    except SystemExit as exc:
        code = exc.code
        if code is None:
            return 0
        return int(code) if isinstance(code, int) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

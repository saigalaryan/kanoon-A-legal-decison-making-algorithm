from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Dict, List

import click

CASES_DATA_PATH = Path("datasets/cases/landmark_cases.csv")
MIN_CASES_IN_DATABASE = 1500
GITHUB_SC_URL = "https://raw.githubusercontent.com/NoelShallum/Indian_SC_Judgment_database/main/final_judge_database.csv"
CASE_COLUMNS = [
    "case_id", "case_name", "year", "court", "state", "crime_type", "ipc_sections",
    "summary", "outcome", "significance", "victim_details", "accused_details",
]


def _shorten(text: object, limit: int = 900) -> str:
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(clean) <= limit:
        return clean
    return clean[:limit].rsplit(" ", 1)[0]


def _write_csv(path: Path, rows: List[Dict[str, str]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = CASE_COLUMNS + ["source_url", "source_query"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def _year(*values: str) -> str | None:
    for value in values:
        match = re.search(r"\b(19|20)\d{2}\b", str(value or ""))
        if match:
            return match.group(0)
    return None


def _normalize_row(source: dict, index: int, source_path: Path) -> Dict[str, str] | None:
    lower = {str(k).strip().lower(): str(v or "").strip() for k, v in source.items()}
    title = (
        lower.get("case title")
        or lower.get("case_title")
        or lower.get("case_name")
        or lower.get("title")
        or lower.get("case")
        or lower.get("petitioner")
    )
    respondent = lower.get("respondent") or lower.get("res")
    if title and respondent and " vs " not in title.lower():
        title = f"{title} vs {respondent}"
    date = (
        lower.get("case date")
        or lower.get("case_date")
        or lower.get("date of judgment")
        or lower.get("judgment_dates")
        or lower.get("date")
        or lower.get("year")
    )
    year = _year(date, title or "")
    if not title or not year:
        return None
    issues = lower.get("issues") or lower.get("summary") or lower.get("full_text") or lower.get("judgment") or title
    decision = lower.get("decision") or lower.get("outcome") or "Not stated in dataset metadata"
    if decision == "0":
        decision = "Dismissed"
    elif decision == "1":
        decision = "Allowed"
    cited = lower.get("cited cases") or lower.get("cited_cases") or ""
    judges = lower.get("judges name(s)") or lower.get("judges") or lower.get("bench") or ""
    source_url = lower.get("source_url") or lower.get("url") or str(source_path)
    return {
        "case_id": f"local-{source_path.stem}-{index}",
        "case_name": title,
        "year": year,
        "court": lower.get("court") or "Supreme Court of India",
        "state": lower.get("state") or "India",
        "crime_type": lower.get("crime_type") or "Supreme Court Judgment",
        "ipc_sections": lower.get("ipc_sections") or lower.get("sections_cited") or "Not stated in dataset metadata",
        "summary": _shorten(issues, 900),
        "outcome": decision,
        "significance": _shorten(lower.get("significance") or f"Bench/Judges: {judges}. Cited cases: {cited}", 900),
        "victim_details": lower.get("victim_details") or "Not stated in dataset metadata",
        "accused_details": lower.get("accused_details") or "Not stated in dataset metadata",
        "source_url": source_url,
        "source_query": str(source_path),
    }


@click.command()
@click.argument("input_csv", required=False)
@click.option("--target", default=MIN_CASES_IN_DATABASE, show_default=True, type=int)
@click.option("--output", default=None)
@click.option("--download-github-sc", is_flag=True, help="Download the public 5000-row Supreme Court CSV first.")
def main(input_csv: str | None, target: int, output: str | None, download_github_sc: bool) -> None:
    if download_github_sc:
        import requests
        source_path = Path("datasets/raw/final_judge_database.csv")
        source_path.parent.mkdir(parents=True, exist_ok=True)
        click.echo("Downloading public Supreme Court CSV...")
        response = requests.get(GITHUB_SC_URL, timeout=(10, 45))
        response.raise_for_status()
        source_path.write_bytes(response.content)
    elif input_csv:
        source_path = Path(input_csv)
    else:
        raise click.ClickException("Provide input_csv or use --download-github-sc.")
    output_path = Path(output) if output else Path(CASES_DATA_PATH).with_name("local_imported_cases.csv")
    rows: List[Dict[str, str]] = []
    with source_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        reader = csv.DictReader(handle)
        for index, row in enumerate(reader, start=1):
            normalized = _normalize_row(row, index, source_path)
            if normalized:
                rows.append(normalized)
            if len(rows) >= target:
                break
    count = _write_csv(output_path, rows)
    if count < target:
        raise click.ClickException(f"Only {count} usable real case rows found in {source_path}.")
    click.echo(f"Imported {count} local case rows into {output_path}")


if __name__ == "__main__":
    main()

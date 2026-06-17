from __future__ import annotations

import asyncio
import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List
from urllib.parse import quote_plus

import click
import requests
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn

from config import CASES_DATA_PATH, INDIAN_KANOON_API_KEY, MIN_CASES_IN_DATABASE, settings
from data_loader import CASE_COLUMNS

console = Console()

SEARCH_QUERIES = [
    ("Murder", "302", "IPC 302 murder conviction"),
    ("Attempt to Murder", "307", "IPC 307 attempt to murder"),
    ("Dowry Death", "304B", "IPC 304B dowry death"),
    ("Cruelty", "498A", "IPC 498A cruelty"),
    ("Rape", "376", "IPC 376 rape"),
    ("Sexual Harassment", "354A", "IPC 354A sexual harassment"),
    ("Stalking", "354D", "IPC 354D stalking"),
    ("Kidnapping", "363", "IPC 363 kidnapping"),
    ("Theft", "379", "IPC 379 theft"),
    ("Robbery", "392", "IPC 392 robbery"),
    ("Dacoity", "395", "IPC 395 dacoity"),
    ("Criminal Breach of Trust", "406", "IPC 406 criminal breach of trust"),
    ("Cheating", "420", "IPC 420 cheating"),
    ("Extortion", "384", "IPC 384 extortion"),
    ("Criminal Intimidation", "506", "IPC 506 criminal intimidation"),
    ("Cybercrime", "66C", "Information Technology Act 66C identity theft"),
    ("Cybercrime", "66D", "Information Technology Act 66D cheating by personation"),
    ("Cybercrime", "67", "Information Technology Act 67 obscene electronic material"),
    ("POCSO", "4", "POCSO Act Section 4 conviction"),
    ("POCSO", "6", "POCSO Act Section 6 aggravated penetrative sexual assault"),
]

HF_DATASET = "sinhal/Indian_Supreme_Court_Judgments"
HF_ROWS_URL = "https://datasets-server.huggingface.co/rows"
NOEL_SC_CSV = "https://raw.githubusercontent.com/NoelShallum/Indian_SC_Judgment_database/main/final_judge_database.csv"


@dataclass(frozen=True)
class HarvestedCase:
    row: Dict[str, str]


def _clean_html(value: object) -> str:
    text = re.sub(r"<[^>]+>", " ", str(value or ""))
    return re.sub(r"\s+", " ", text).strip()


def _extract_year(*values: str) -> str | None:
    for value in values:
        match = re.search(r"\b(19|20)\d{2}\b", value)
        if match:
            return match.group(0)
    return None


def _docs_from_payload(payload: object) -> List[dict]:
    if isinstance(payload, dict):
        docs = payload.get("docs") or payload.get("results") or []
        return docs if isinstance(docs, list) else []
    return payload if isinstance(payload, list) else []


class IndianKanoonCaseImporter:
    def __init__(self, api_key: str, requests_per_minute: int = 10):
        if not api_key:
            raise RuntimeError("INDIAN_KANOON_API_KEY is required to import real cases.")
        self.api_key = api_key
        self.delay = max(6.0, 60.0 / max(1, requests_per_minute))

    async def _search(self, session: aiohttp.ClientSession, query: str, page: int) -> List[dict]:
        params = {"formInput": query, "pagenum": str(page)}
        last_error: Exception | None = None
        for attempt in range(5):
            try:
                async with session.get("https://api.indiankanoon.org/search/", params=params, timeout=45) as response:
                    if response.status == 429:
                        await asyncio.sleep((2**attempt) * self.delay)
                        continue
                    response.raise_for_status()
                    return _docs_from_payload(await response.json())
            except Exception as exc:
                last_error = exc
                await asyncio.sleep(2**attempt)
        raise RuntimeError(f"Indian Kanoon search failed for query '{query}', page {page}: {last_error}")

    def _normalize(self, doc: dict, crime_type: str, section: str, query: str) -> HarvestedCase | None:
        title = _clean_html(doc.get("title") or doc.get("doc_title") or doc.get("headline"))
        headline = _clean_html(doc.get("headline") or doc.get("fragment") or doc.get("snippet"))
        case_id = str(doc.get("tid") or doc.get("docid") or doc.get("id") or "").strip()
        court = _clean_html(doc.get("docsource") or doc.get("court") or "Not stated in Indian Kanoon search metadata")
        year = _extract_year(title, headline)
        if not title or not case_id or not year:
            return None
        source_url = f"https://indiankanoon.org/doc/{case_id}/"
        not_stated = "Not stated in Indian Kanoon search metadata; open source_url for full judgment."
        return HarvestedCase({
            "case_id": f"ik-{case_id}",
            "case_name": title,
            "year": year,
            "court": court,
            "state": "Not stated in Indian Kanoon search metadata",
            "crime_type": crime_type,
            "ipc_sections": section,
            "summary": headline or title,
            "outcome": not_stated,
            "significance": not_stated,
            "victim_details": not_stated,
            "accused_details": not_stated,
            "source_url": source_url,
            "source_query": query,
        })

    async def harvest(self, target: int, pages_per_query: int = 30) -> List[Dict[str, str]]:
        import aiohttp

        headers = {"Authorization": f"Token {self.api_key}"}
        rows: Dict[str, Dict[str, str]] = {}
        async with aiohttp.ClientSession(headers=headers) as session:
            with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TaskProgressColumn(), console=console) as progress:
                task = progress.add_task("Importing real Indian Kanoon case metadata", total=target)
                for crime_type, section, query in SEARCH_QUERIES:
                    for page in range(pages_per_query):
                        docs = await self._search(session, query, page)
                        if not docs:
                            break
                        for doc in docs:
                            item = self._normalize(doc, crime_type, section, query)
                            if item and item.row["case_id"] not in rows:
                                rows[item.row["case_id"]] = item.row
                                progress.update(task, completed=min(len(rows), target))
                                if len(rows) >= target:
                                    return list(rows.values())
                        await asyncio.sleep(self.delay)
        return list(rows.values())


def _write_csv(path: Path, rows: Iterable[Dict[str, str]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = CASE_COLUMNS + ["source_url", "source_query"]
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def _listify_sections(value: object) -> str:
    if isinstance(value, list):
        return ";".join(str(item).strip() for item in value if str(item).strip())
    text = str(value or "").strip()
    if not text:
        return ""
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return ";".join(str(item).strip() for item in parsed if str(item).strip())
    except Exception:
        pass
    return re.sub(r"\s+", " ", text)


def _shorten(text: object, limit: int = 900) -> str:
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    return clean[:limit].rsplit(" ", 1)[0] if len(clean) > limit else clean


class HuggingFaceSupremeCourtImporter:
    def __init__(self, dataset: str = HF_DATASET):
        self.dataset = dataset

    def _fetch_page(self, offset: int, length: int) -> List[dict]:
        params = {"dataset": self.dataset, "config": "default", "split": "train", "offset": offset, "length": length}
        last_error: Exception | None = None
        for attempt in range(5):
            try:
                response = requests.get(HF_ROWS_URL, params=params, timeout=(10, 30))
                response.raise_for_status()
                payload = response.json()
                return [item.get("row", {}) for item in payload.get("rows", [])]
            except Exception as exc:
                last_error = exc
        raise RuntimeError(f"Hugging Face rows API failed at offset {offset}: {last_error}")

    def _normalize(self, row: dict) -> Dict[str, str] | None:
        case_no = str(row.get("case_no") or "").strip()
        diary_no = str(row.get("diary_no") or "").strip()
        date = str(row.get("judgment_dates") or "").strip()
        title_parts = [str(row.get("pet") or "").strip(), str(row.get("res") or "").strip()]
        title = " vs ".join(part for part in title_parts if part)
        if not title:
            title = case_no or diary_no
        year_match = re.search(r"\b(19|20)\d{2}\b", date)
        if not title or not year_match:
            return None
        sections = _listify_sections(row.get("sections_cited"))
        source_url = str(row.get("temp_link") or "").strip()
        if source_url and not source_url.startswith("http"):
            source_url = f"https://main.sci.gov.in/{source_url.lstrip('/')}"
        full_text = row.get("full_text") or ""
        outcome = str(row.get("outcome") or "Not stated in dataset metadata").strip()
        return {
            "case_id": f"hf-sc-{row.get('csv_id') or diary_no or case_no}".replace(" ", "-")[:180],
            "case_name": title,
            "year": year_match.group(0),
            "court": "Supreme Court of India",
            "state": "India",
            "crime_type": "Supreme Court Judgment",
            "ipc_sections": sections or "Not stated in dataset metadata",
            "summary": _shorten(full_text, 900) or "Judgment text available in source dataset.",
            "outcome": outcome,
            "significance": "Imported from public Supreme Court judgment dataset for legal RAG retrieval.",
            "victim_details": "Not stated in dataset metadata",
            "accused_details": "Not stated in dataset metadata",
            "source_url": source_url,
            "source_query": self.dataset,
        }

    def harvest(self, target: int, page_size: int = 100) -> List[Dict[str, str]]:
        rows: Dict[str, Dict[str, str]] = {}
        offset = 0
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), TaskProgressColumn(), console=console) as progress:
            task = progress.add_task("Importing public Supreme Court judgments", total=target)
            while len(rows) < target:
                page = self._fetch_page(offset, min(page_size, target - len(rows)))
                if not page:
                    break
                for source in page:
                    item = self._normalize(source)
                    if item:
                        rows[item["case_id"]] = item
                        progress.update(task, completed=min(len(rows), target))
                offset += page_size
        return list(rows.values())[:target]


class GithubSupremeCourtCsvImporter:
    def __init__(self, url: str = NOEL_SC_CSV):
        self.url = url

    def harvest(self, target: int) -> List[Dict[str, str]]:
        response = requests.get(self.url, timeout=(10, 45))
        response.raise_for_status()
        decoded = response.content.decode("utf-8-sig", errors="replace").splitlines()
        reader = csv.DictReader(decoded)
        rows: List[Dict[str, str]] = []
        for index, source in enumerate(reader, start=1):
            lower = {str(k).strip().lower(): str(v or "").strip() for k, v in source.items()}
            title = lower.get("case title") or lower.get("case_title") or lower.get("title") or lower.get("case")
            date = lower.get("case date") or lower.get("case_date") or lower.get("date")
            issues = lower.get("issues") or lower.get("issue") or lower.get("summary") or ""
            decision = lower.get("decision") or ""
            cited = lower.get("cited cases") or lower.get("cited_cases") or ""
            judges = lower.get("judges name(s)") or lower.get("judges") or lower.get("bench") or ""
            year = _extract_year(date or title or issues)
            if not title or not year:
                continue
            outcome = {"0": "Dismissed", "1": "Allowed"}.get(decision, decision or "Not stated in dataset metadata")
            rows.append({
                "case_id": f"github-noel-sc-{index}",
                "case_name": title,
                "year": year,
                "court": "Supreme Court of India",
                "state": "India",
                "crime_type": "Supreme Court Judgment",
                "ipc_sections": "Not stated in dataset metadata",
                "summary": _shorten(issues or title, 900),
                "outcome": outcome,
                "significance": _shorten(f"Bench/Judges: {judges}. Cited cases: {cited}", 900),
                "victim_details": "Not stated in dataset metadata",
                "accused_details": "Not stated in dataset metadata",
                "source_url": self.url,
                "source_query": "NoelShallum/Indian_SC_Judgment_database final_judge_database.csv",
            })
            if len(rows) >= target:
                break
        return rows


@click.group()
def cli() -> None:
    pass


@cli.command("import-indian-kanoon")
@click.option("--target", default=MIN_CASES_IN_DATABASE, show_default=True, type=int)
@click.option("--output", default=None, help="Output CSV path. Defaults to datasets/cases/indian_kanoon_cases.csv.")
@click.option("--pages-per-query", default=30, show_default=True, type=int)
def import_indian_kanoon(target: int, output: str | None, pages_per_query: int) -> None:
    settings.require_indian_kanoon()
    output_path = Path(output) if output else Path(CASES_DATA_PATH).with_name("indian_kanoon_cases.csv")
    rows = asyncio.run(IndianKanoonCaseImporter(INDIAN_KANOON_API_KEY).harvest(target, pages_per_query))
    count = _write_csv(output_path, rows)
    if count < target:
        raise click.ClickException(f"Only {count} real cases were imported. Increase --pages-per-query or add more source queries.")
    console.print(f"[green]Imported {count} real case metadata records into {output_path}[/green]")


@cli.command("import-supreme-court")
@click.option("--target", default=MIN_CASES_IN_DATABASE, show_default=True, type=int)
@click.option("--output", default=None, help="Output CSV path. Defaults to datasets/cases/supreme_court_cases.csv.")
def import_supreme_court(target: int, output: str | None) -> None:
    output_path = Path(output) if output else Path(CASES_DATA_PATH).with_name("supreme_court_cases.csv")
    rows = HuggingFaceSupremeCourtImporter().harvest(target)
    count = _write_csv(output_path, rows)
    if count < target:
        raise click.ClickException(f"Only {count} real cases were imported from the public dataset.")
    console.print(f"[green]Imported {count} real Supreme Court judgment records into {output_path}[/green]")


@cli.command("import-github-supreme-court")
@click.option("--target", default=MIN_CASES_IN_DATABASE, show_default=True, type=int)
@click.option("--output", default=None, help="Output CSV path. Defaults to datasets/cases/github_supreme_court_cases.csv.")
def import_github_supreme_court(target: int, output: str | None) -> None:
    output_path = Path(output) if output else Path(CASES_DATA_PATH).with_name("github_supreme_court_cases.csv")
    rows = GithubSupremeCourtCsvImporter().harvest(target)
    count = _write_csv(output_path, rows)
    if count < target:
        raise click.ClickException(f"Only {count} real cases were imported from the GitHub Supreme Court CSV.")
    console.print(f"[green]Imported {count} real Supreme Court judgment records into {output_path}[/green]")


@cli.command("count")
@click.option("--path", default=str(CASES_DATA_PATH))
def count(path: str) -> None:
    from data_loader import DataLoader
    df = DataLoader().load_landmark_cases(path)
    console.print(f"[green]{len(df)} verified case records available.[/green]")


if __name__ == "__main__":
    cli()

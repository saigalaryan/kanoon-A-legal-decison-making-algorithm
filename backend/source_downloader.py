from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List
from urllib.parse import unquote, urlparse

import click
import requests
from rich.console import Console
from rich.table import Table

console = Console()

RAW_DIR = Path("datasets/raw")
EXTRACTED_DIR = Path("datasets/raw/extracted")
PROVENANCE_FILE = Path("datasets/raw/provenance.json")


DEFAULT_URLS = [
    "https://data.opencity.in/dataset/b2d3ff5c-b109-42ad-afe0-b244c26505cd/resource/a4496020-4d71-4533-9041-d18e3bedb911/download/2176f9d3-19ea-4280-9b82-e643cfb5255d.csv",
    "https://data.opencity.in/dataset/b2d3ff5c-b109-42ad-afe0-b244c26505cd/resource/b976380f-d61e-42cc-852a-eb209d661660/download/3ce372d7-27fd-407f-9ff4-d66378774975.csv",
    "https://raw.githubusercontent.com/navneet-nmk/Indian-Crime-Data/master/crime_data.csv",
]


@dataclass
class SourceRecord:
    url: str
    saved_path: str
    sha256: str
    bytes: int
    extracted_files: List[str]


def _safe_name(url: str, content_type: str = "") -> str:
    parsed = urlparse(url)
    name = unquote(Path(parsed.path).name)
    if not name or "." not in name:
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
        ext = ".zip" if "zip" in content_type else ".csv" if "csv" in content_type else ".dat"
        name = f"source-{digest}{ext}"
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_url(url: str, output_dir: Path = RAW_DIR) -> SourceRecord:
    output_dir.mkdir(parents=True, exist_ok=True)
    headers = {
        "User-Agent": "KANOON academic data importer/1.0",
        "Accept": "text/csv,application/zip,application/octet-stream,*/*",
        "Referer": "https://data.opencity.in/",
    }
    with requests.get(url, headers=headers, stream=True, timeout=90, allow_redirects=True) as response:
        response.raise_for_status()
        name = _safe_name(response.url, response.headers.get("content-type", ""))
        path = output_dir / name
        with path.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)
    extracted: List[str] = []
    if zipfile.is_zipfile(path):
        target = EXTRACTED_DIR / path.stem
        target.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path) as archive:
            archive.extractall(target)
        extracted = [str(p) for p in target.rglob("*") if p.is_file()]
    return SourceRecord(url=url, saved_path=str(path), sha256=_sha256(path), bytes=path.stat().st_size, extracted_files=extracted)


def save_provenance(records: Iterable[SourceRecord]) -> None:
    PROVENANCE_FILE.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if PROVENANCE_FILE.exists():
        existing = json.loads(PROVENANCE_FILE.read_text(encoding="utf-8"))
    existing.extend(asdict(record) for record in records)
    PROVENANCE_FILE.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def inspect_csv(path: Path, sample_rows: int = 3) -> dict:
    with path.open("r", encoding="utf-8-sig", newline="", errors="replace") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for _, row in zip(range(sample_rows), reader):
            rows.append(row)
        return {"path": str(path), "columns": reader.fieldnames or [], "sample": rows}


def csv_files() -> List[Path]:
    files = list(RAW_DIR.glob("*.csv")) + list(EXTRACTED_DIR.rglob("*.csv"))
    return sorted(set(files))


@click.group()
def cli() -> None:
    pass


@cli.command()
@click.argument("urls", nargs=-1)
def download(urls: tuple[str, ...]) -> None:
    records = []
    for url in urls or tuple(DEFAULT_URLS):
        console.print(f"[cyan]Downloading[/cyan] {url}")
        records.append(download_url(url))
    save_provenance(records)
    table = Table(title="Downloaded Sources")
    table.add_column("Path")
    table.add_column("Bytes", justify="right")
    table.add_column("Extracted", justify="right")
    for record in records:
        table.add_row(record.saved_path, str(record.bytes), str(len(record.extracted_files)))
    console.print(table)


@cli.command("inspect")
def inspect() -> None:
    table = Table(title="CSV Sources")
    table.add_column("Path")
    table.add_column("Columns")
    for path in csv_files():
        info = inspect_csv(path, 1)
        columns = ", ".join(info["columns"][:12]).encode("ascii", "replace").decode("ascii")
        table.add_row(info["path"], columns)
    console.print(table)


if __name__ == "__main__":
    cli()

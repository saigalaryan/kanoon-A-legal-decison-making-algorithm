from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Dict, Iterable, List

import click
from rich.console import Console

console = Console()
RAW_DIR = Path("datasets/raw")
OUTPUT = Path("datasets/ncrb/normalized_ncrb.csv")
NCRB_COLUMNS = [
    "year", "state", "city", "crime_type", "ipc_section", "cases_registered",
    "cases_chargesheeted", "cases_convicted", "victims_male", "victims_female", "victims_children",
]

WIDE_COLUMN_TO_SECTION = {
    "Murder": "302",
    "Attempt to commit Murder": "307",
    "Culpable Homicide not amounting to Murder": "304",
    "Rape": "376",
    "Attempt to commit Rape": "376",
    "Kidnapping & Abduction_Total": "363",
    "Dacoity": "395",
    "Robbery": "392",
    "Theft": "379",
    "Criminal Breach of Trust": "406",
    "Cheating": "420",
    "Forgery": "",
    "Arson": "426",
    "Dowry Deaths": "304B",
    "Assault on Women with intent to outrage her Modesty": "354",
    "Sexual Harassment": "354A",
    "Assault or use of criminal force to women with intent to Disrobe": "354B",
    "Voyeurism": "354C",
    "Stalking": "354D",
    "Insult to the Modesty of Women": "509",
    "Cruelty by Husband or his Relatives": "498A",
    "Extortion": "384",
    "HumanTrafficking": "",
    "Other IPC crimes": "",
    "Total Cognizable IPC crimes": "",
}

METRO_STATE = {
    "Ahmedabad": "Gujarat",
    "Bengaluru": "Karnataka",
    "Chennai": "Tamil Nadu",
    "Coimbatore": "Tamil Nadu",
    "Delhi City": "Delhi",
    "Ghaziabad": "Uttar Pradesh",
    "Hyderabad": "Telangana",
    "Indore": "Madhya Pradesh",
    "Jaipur": "Rajasthan",
    "Kanpur": "Uttar Pradesh",
    "Kochi": "Kerala",
    "Kolkata": "West Bengal",
    "Kozhikode": "Kerala",
    "Lucknow": "Uttar Pradesh",
    "Mumbai": "Maharashtra",
    "Nagpur": "Maharashtra",
    "Patna": "Bihar",
    "Pune": "Maharashtra",
    "Surat": "Gujarat",
}

OPENCITY_FILES = {
    "2176f9d3-19ea-4280-9b82-e643cfb5255d.csv": ("Crimes Against Women", ""),
    "3ce372d7-27fd-407f-9ff4-d66378774975.csv": ("Cybercrime", "66"),
}


def _clean_int(value: str) -> str:
    text = str(value or "").strip().replace(",", "")
    if text == "":
        return ""
    try:
        return str(int(float(text)))
    except ValueError:
        return ""


def _open_csv(path: Path):
    return path.open("r", encoding="utf-8-sig", errors="replace", newline="")


def normalize_wide_crime_data(path: Path) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    with _open_csv(path) as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "States/UTs" not in reader.fieldnames or "Year" not in reader.fieldnames:
            return rows
        crime_columns = [column for column in WIDE_COLUMN_TO_SECTION if column in reader.fieldnames]
        for source_row in reader:
            state = source_row.get("States/UTs", "").strip()
            district = source_row.get("District", "").strip()
            year = _clean_int(source_row.get("Year", ""))
            if not state or not year:
                continue
            for crime_type in crime_columns:
                cases = _clean_int(source_row.get(crime_type, ""))
                if cases == "":
                    continue
                rows.append({
                    "year": year,
                    "state": state,
                    "city": district,
                    "crime_type": crime_type,
                    "ipc_section": WIDE_COLUMN_TO_SECTION[crime_type],
                    "cases_registered": cases,
                    "cases_chargesheeted": "",
                    "cases_convicted": "",
                    "victims_male": "",
                    "victims_female": "",
                    "victims_children": "",
                })
    return rows


def normalize_opencity_metro(path: Path, crime_type: str, section: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    with _open_csv(path) as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "Cities" not in reader.fieldnames:
            return rows
        for source_row in reader:
            city = source_row.get("Cities", "").strip()
            if not city or city.upper().startswith("TOTAL"):
                continue
            for year in ("2020", "2021", "2022"):
                cases = _clean_int(source_row.get(year, ""))
                if cases == "":
                    continue
                rows.append({
                    "year": year,
                    "state": METRO_STATE.get(city, ""),
                    "city": city,
                    "crime_type": crime_type,
                    "ipc_section": section,
                    "cases_registered": cases,
                    "cases_chargesheeted": "",
                    "cases_convicted": "",
                    "victims_male": "",
                    "victims_female": "",
                    "victims_children": "",
                })
    return rows


def build_rows(raw_dir: Path) -> List[Dict[str, str]]:
    output: List[Dict[str, str]] = []
    for path in sorted(raw_dir.glob("*.csv")):
        if path.name == "crime_data.csv":
            output.extend(normalize_wide_crime_data(path))
        elif path.name in OPENCITY_FILES:
            output.extend(normalize_opencity_metro(path, *OPENCITY_FILES[path.name]))
    unique: Dict[tuple, Dict[str, str]] = {}
    for row in output:
        key = (row["year"], row["state"], row["city"], row["crime_type"], row["ipc_section"], row["cases_registered"])
        unique[key] = row
    return list(unique.values())


@click.command()
@click.option("--raw-dir", default=str(RAW_DIR), show_default=True)
@click.option("--output", default=str(OUTPUT), show_default=True)
def main(raw_dir: str, output: str) -> None:
    rows = build_rows(Path(raw_dir))
    if not rows:
        raise click.ClickException("No supported NCRB CSV rows found. Run source_downloader.py download first.")
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=NCRB_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    console.print(f"[green]Wrote {len(rows)} normalized NCRB rows to {output_path}[/green]")


if __name__ == "__main__":
    main()

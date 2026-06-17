from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional

from config import settings


def _read_csv(path: Path) -> List[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        return list(csv.DictReader(handle))


def _to_int(value) -> int:
    try:
        text = str(value or "").strip().replace(",", "")
        return int(float(text)) if text else 0
    except ValueError:
        return 0


def ncrb_rows(crime_type: Optional[str] = None, state: Optional[str] = None, year: Optional[int] = None) -> List[dict]:
    rows = _read_csv(Path(settings.ncrb_data_path) / "normalized_ncrb.csv")
    output = []
    for row in rows:
        if crime_type and crime_type.lower() not in row.get("crime_type", "").lower():
            continue
        if state and row.get("state", "").lower() != state.lower():
            continue
        if year and _to_int(row.get("year")) != int(year):
            continue
        clean = dict(row)
        for column in ["year", "cases_registered", "cases_chargesheeted", "cases_convicted", "victims_male", "victims_female", "victims_children"]:
            clean[column] = _to_int(clean.get(column))
        output.append(clean)
    return output


def crime_type_counts() -> List[dict]:
    counts: Dict[str, int] = defaultdict(int)
    for row in ncrb_rows():
        counts[row["crime_type"]] += _to_int(row.get("cases_registered"))
    return [{"crime_type": key, "cases_registered": value} for key, value in sorted(counts.items(), key=lambda item: item[1], reverse=True)]


def csv_record_count(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        return sum(1 for _ in reader)


def csv_record_count_many(paths: List[Path]) -> int:
    return sum(csv_record_count(path) for path in paths if path.exists())

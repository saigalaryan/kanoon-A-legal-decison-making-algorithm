from __future__ import annotations

import ast
import csv
from pathlib import Path
from urllib.request import urlopen

OUTPUT = Path("datasets/cases/public_bail_judgments_cases.csv")
SOURCE_URL = "https://raw.githubusercontent.com/SnehaDeshmukh28/IndianBailJudgments-1200/main/indian_bail_judgments.csv"
SOURCE_PAGE = "https://github.com/SnehaDeshmukh28/IndianBailJudgments-1200"

FIELDNAMES = [
    "case_id", "case_name", "year", "court", "state", "crime_type", "ipc_sections",
    "summary", "outcome", "significance", "victim_details", "accused_details",
    "source_url", "source_query",
]

CRIME_MAP = {
    "Domestic Violence": "Domestic Violence",
    "Dowry": "Dowry Harassment",
    "Sexual Offense": "Rape",
    "Murder": "Murder",
    "Attempt to Murder": "Attempt to Murder",
    "Cybercrime": "Cyber Financial Fraud",
    "Cyber Crime": "Cyber Financial Fraud",
    "Fraud": "Cheating and Fraud",
    "Fraud or Cheating": "Cheating and Fraud",
    "Theft": "Theft",
    "Theft or Robbery": "Robbery",
    "Robbery": "Robbery",
    "Narcotics": "Drug Offence",
    "Kidnapping": "Kidnapping",
    "Assault": "Assault",
}


def clean(value: object, fallback: str = "Not stated in source metadata") -> str:
    text = " ".join(str(value or "").replace("\ufeff", "").split())
    return text or fallback


def parse_sections(value: str) -> str:
    try:
        parsed = ast.literal_eval(value or "[]")
        if isinstance(parsed, list):
            sections = ";".join(clean(item, "").strip() for item in parsed if clean(item, "").strip())
            return sections or "Not stated in source metadata"
    except Exception:
        pass
    return clean(value, "Not stated in source metadata")


def year_from_date(value: str) -> str:
    text = clean(value, "")
    return text[:4] if len(text) >= 4 and text[:4].isdigit() else "2025"


def normalize_crime(value: str) -> str:
    raw = clean(value, "Other Criminal Case")
    return CRIME_MAP.get(raw, raw)


def import_cases() -> int:
    with urlopen(SOURCE_URL, timeout=60) as response:
        text = response.read().decode("utf-8-sig", errors="replace").splitlines()

    rows = []
    for source in csv.DictReader(text):
        case_id = clean(source.get("case_id"), "")
        title = clean(source.get("case_title"), "")
        if not case_id or not title:
            continue
        crime_type = normalize_crime(source.get("crime_type", ""))
        outcome = clean(source.get("bail_outcome_label_detailed") or source.get("bail_outcome"))
        summary = clean(source.get("summary") or source.get("facts"))
        reasoning = clean(source.get("judgment_reason"))
        legal_issues = clean(source.get("legal_issues"), "")
        rows.append({
            "case_id": f"public-bail-{case_id}",
            "case_name": title,
            "year": year_from_date(source.get("date", "")),
            "court": clean(source.get("court")),
            "state": clean(source.get("region")),
            "crime_type": crime_type,
            "ipc_sections": parse_sections(source.get("ipc_sections", "")),
            "summary": summary[:900],
            "outcome": outcome[:700],
            "significance": clean(f"{reasoning} Legal issues: {legal_issues}")[:900],
            "victim_details": "Not stated in source metadata",
            "accused_details": clean(source.get("accused_name")),
            "source_url": SOURCE_PAGE,
            "source_query": "IndianBailJudgments-1200, CC BY 4.0 public dataset",
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    count = import_cases()
    print(f"Wrote {count} real public bail judgment records to {OUTPUT}")

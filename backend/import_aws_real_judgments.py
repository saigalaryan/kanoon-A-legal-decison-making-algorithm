from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import re
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

OUTPUT = Path("datasets/cases/aws_real_judgments_cases.csv")
SC_BUCKET = "https://indian-supreme-court-judgments.s3.amazonaws.com"
HC_BUCKET = "https://indian-high-court-judgments.s3.ap-south-1.amazonaws.com"

FIELDNAMES = [
    "case_id", "case_name", "year", "court", "state", "crime_type", "ipc_sections",
    "summary", "outcome", "significance", "victim_details", "accused_details",
    "source_url", "source_query",
]

CRIME_RULES = [
    ("Murder", ["302"], ["murder", "homicide", "culpable homicide", "death sentence", "dead body"]),
    ("Attempt to Murder", ["307"], ["attempt to murder", "attempted murder", "shot at", "stab injury"]),
    ("Dowry Death", ["304B"], ["dowry death", "bride burning", "unnatural death of wife"]),
    ("Domestic Violence", ["498A", "323", "506"], ["domestic violence", "wife beating", "matrimonial violence", "husband assaulted", "protection of women from domestic violence"]),
    ("Dowry Harassment", ["498A"], ["dowry", "cruelty by husband", "cruelty to wife", "matrimonial cruelty"]),
    ("Rape", ["376", "376A", "376AB", "376B", "376C", "376D", "376DA", "376DB"], ["rape", "sexual assault", "gang rape", "prosecutrix"]),
    ("POCSO Offence", ["POCSO", "4", "5", "6", "7", "8", "9", "10", "11", "12"], ["pocso", "minor victim", "child sexual", "penetrative sexual assault", "aggravated sexual assault"]),
    ("Sexual Harassment", ["354A", "509"], ["sexual harassment", "unwelcome sexual", "sexually coloured remarks", "modesty", "outraging modesty", "insult modesty"]),
    ("Assault on Woman", ["354", "354B"], ["outrage modesty", "molestation", "assault woman", "criminal force woman"]),
    ("Stalking", ["354D"], ["stalking", "followed the complainant", "repeatedly contacted", "kept following", "unwanted calls"]),
    ("Voyeurism", ["354C", "66E"], ["voyeurism", "private video", "capturing image", "captured the image", "privacy", "changing room", "bathroom"]),
    ("Theft", ["379", "380", "381"], ["theft", "stolen property", "stolen articles", "dishonestly removed"]),
    ("Robbery", ["392", "393", "394", "397"], ["robbery", "robbed", "snatching", "loot"]),
    ("Dacoity", ["395", "396", "399", "402"], ["dacoity", "gang robbery", "five or more"]),
    ("Cheating and Fraud", ["406", "409", "420", "467", "468", "471"], ["cheating", "fraud", "breach of trust", "forgery", "forged document"]),
    ("Cyber Financial Fraud", ["66C", "66D", "43"], ["cyber fraud", "online fraud", "upi", "otp", "identity theft", "personation by computer"]),
    ("Cyber Harassment", ["67", "67A", "66E", "72"], ["obscene electronic", "fake profile", "social media", "electronic transmission"]),
    ("Kidnapping", ["363", "364", "364A", "365", "366"], ["kidnapping", "abduction", "kidnapped", "abducted"]),
    ("Extortion", ["384", "385", "386", "387", "388", "389"], ["extortion", "blackmail", "ransom", "put in fear"]),
    ("Criminal Intimidation", ["503", "506", "507"], ["criminal intimidation", "threatened", "threat to kill", "death threat"]),
    ("Assault", ["323", "324", "325", "326"], ["assault", "grievous hurt", "voluntarily causing hurt", "dangerous weapon"]),
    ("Property Mischief", ["426", "427", "435", "436"], ["mischief", "property damage", "damaged property", "fire or explosive"]),
    ("Criminal Trespass", ["441", "447", "448", "452"], ["criminal trespass", "house trespass", "house breaking", "unlawful entry"]),
    ("Defamation and Insult", ["499", "500", "504"], ["defamation", "intentional insult", "reputation"]),
    ("Public Servant Obstruction", ["186", "353", "332", "333"], ["public servant", "obstructed", "deter public servant", "assault public servant", "government servant"]),
    ("Rioting", ["147", "148", "149", "151", "152"], ["rioting", "unlawful assembly", "armed with deadly weapon", "common object", "mob violence", "stone pelting"]),
    ("Human Trafficking", ["370", "370A", "372", "373"], ["trafficking", "forced labour", "sexual exploitation", "prostitution"]),
    ("Drug Offence", ["NDPS", "20", "21", "22", "27", "29"], ["narcotic", "ganja", "heroin", "charas", "psychotropic", "ndps"]),
    ("Arms Offence", ["Arms Act", "25", "27"], ["arms act", "firearm", "pistol", "revolver", "ammunition"]),
    ("SC/ST Atrocities", ["SC/ST", "Atrocities Act"], ["scheduled caste", "scheduled tribe", "atrocity", "caste abuse"]),
    ("Acid Attack", ["326A", "326B"], ["acid attack", "acid thrown", "threw acid", "acid victim", "burn injury by acid"]),
    ("Hit and Run", ["279", "304A", "337", "338"], ["rash driving", "motor accident", "hit and run", "negligent driving"]),
]

CRIME_RULES = [
    ("Cyber Terrorism", ["66F"], ["cyber terrorism", "critical infrastructure", "restricted government system", "national security"]),
    ("Identity Theft", ["66C"], ["identity theft", "password", "electronic signature", "unique identification", "sim swap", "aadhaar", "pan card"]),
    ("Cyber Impersonation", ["66D"], ["cheating by personation", "personation by computer", "fake profile", "impersonation", "pretending to be"]),
    ("Data Privacy Breach", ["66E", "72", "72A"], ["violation of privacy", "breach of confidentiality", "personal information", "private image", "data leak"]),
    ("Criminal Breach of Trust", ["406", "409"], ["criminal breach of trust", "entrusted", "misappropriation", "entrustment"]),
    ("Forgery and Document Fraud", ["467", "468", "471", "420"], ["forgery", "forged document", "fake signature", "fabricated document", "false certificate"]),
    ("Negligent Death", ["304A"], ["causing death by negligence", "death by negligence", "medical negligence", "rash and negligent"]),
    ("Accident Injury", ["337", "338", "279"], ["causing hurt by rash", "grievous hurt by rash", "accident injury", "rash driving"]),
    ("House Trespass", ["448", "452"], ["house trespass", "house-trespass", "house breaking", "entered the house"]),
    ("Unlawful Assembly", ["147", "149"], ["unlawful assembly", "common object", "member of unlawful assembly"]),
] + CRIME_RULES

STATE_HINTS = {
    "patna": "Bihar", "delhi": "Delhi", "bombay": "Maharashtra", "madras": "Tamil Nadu",
    "karnataka": "Karnataka", "kerala": "Kerala", "calcutta": "West Bengal", "rajasthan": "Rajasthan",
    "allahabad": "Uttar Pradesh", "gujarat": "Gujarat", "chhattisgarh": "Chhattisgarh",
    "jharkhand": "Jharkhand", "madhya": "Madhya Pradesh", "punjab": "Punjab", "haryana": "Haryana",
    "gauhati": "Assam", "orissa": "Odisha", "telangana": "Telangana", "andhra": "Andhra Pradesh",
}


def fetch(url: str, timeout: int = 90) -> bytes:
    with urlopen(url, timeout=timeout) as response:
        return response.read()


def strip_html(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_title(raw_html: str, fallback: str) -> str:
    aria = re.search(r'aria-label="([^"]+?)\s+pdf"', raw_html or "", flags=re.I)
    if aria:
        value = html.unescape(aria.group(1))
        value = re.sub(r"\.Array\[\d+\]\.", " ", value)
        return re.sub(r"\s+", " ", value).strip()
    text = strip_html(raw_html)
    return text[:160].strip() or fallback


def extract_date(raw_html: str, fallback_year: int) -> tuple[str, str]:
    match = re.search(r"Decision Date\s*:\s*</span>\s*<font[^>]*>\s*([0-9]{2}-[0-9]{2}-[0-9]{4})", raw_html or "", flags=re.I)
    if match:
        date = match.group(1)
        return date[-4:], date
    match = re.search(r"\b(19|20)\d{2}\b", raw_html or "")
    year = match.group(0) if match else str(fallback_year)
    return year, year


def extract_outcome(raw_html: str) -> str:
    match = re.search(r"Disposal Nature\s*:\s*</span>\s*<font[^>]*>\s*([^<]+)", raw_html or "", flags=re.I)
    return strip_html(match.group(1)) if match else "Judgment/order metadata imported from public AWS Open Data."


def find_sections(text: str) -> list[str]:
    found = set()
    upper = text.upper()
    for _, sections, _ in CRIME_RULES:
        for section in sections:
            if not section:
                continue
            if section.isdigit():
                if re.search(rf"(?:IPC|I\.P\.C\.|SECTION|SECTIONS|SEC\.|S\.|U/S|UNDER)\D{{0,30}}{re.escape(section)}(?:\b|[\(/])", upper, flags=re.I):
                    found.add(section)
            elif section.upper() in upper:
                found.add(section)
    return sorted(found)


def classify(text: str) -> tuple[str | None, list[str]]:
    upper = text.upper()
    lower = text.lower()
    best = (0, None, [])
    for crime, sections, keywords in CRIME_RULES:
        score = 0
        matched_sections = []
        for section in sections:
            if section.isdigit():
                if re.search(rf"(?:IPC|I\.P\.C\.|SECTION|SECTIONS|SEC\.|S\.|U/S|UNDER)\D{{0,30}}{re.escape(section)}(?:\b|[\(/])", upper, flags=re.I):
                    score += 4
                    matched_sections.append(section)
            elif section.upper() in upper:
                score += 4
                matched_sections.append(section)
        for keyword in keywords:
            if keyword in lower:
                score += 2
        if score > best[0]:
            best = (score, crime, matched_sections)
    if best[0] < 3:
        return None, []
    sections = best[2] or find_sections(text)
    return best[1], sections or ["Not stated in metadata"]


def state_from_court(court: str) -> str:
    lower = court.lower()
    for hint, state in STATE_HINTS.items():
        if hint in lower:
            return state
    return "India"


def stable_case_id(row: dict) -> str:
    basis = "|".join([
        str(row.get("source_url", "")),
        str(row.get("case_name", "")),
        str(row.get("court", "")),
        str(row.get("year", "")),
    ]).lower()
    return f"aws-{hashlib.sha1(basis.encode('utf-8', errors='replace')).hexdigest()[:12]}"


def row_from_metadata(obj: dict, filename: str, source_url: str, source_name: str, fallback_year: int) -> dict | None:
    raw_html = str(obj.get("raw_html") or "")
    text = strip_html(raw_html)
    crime, sections = classify(text)
    if not crime:
        return None
    court = str(obj.get("court_name") or obj.get("court") or "Supreme Court of India" if source_name.startswith("Indian Supreme") else "Indian High Court")
    title = extract_title(raw_html, filename.replace(".json", ""))
    year, date = extract_date(raw_html, fallback_year)
    sections_text = ";".join(sections)
    row = {
        "case_id": "",
        "case_name": title[:240],
        "year": year,
        "court": court,
        "state": state_from_court(court),
        "crime_type": crime,
        "ipc_sections": sections_text,
        "summary": (
            f"Real Indian judgment/order metadata from {court}. "
            f"Matched to {crime} using sections/keywords: {sections_text}. "
            f"Case title: {title}."
        )[:900],
        "outcome": extract_outcome(raw_html),
        "significance": f"Matched {crime} using IPC/keyword filters from {source_name}. Decision/date metadata: {date}.",
        "victim_details": "Not stated in source metadata",
        "accused_details": "Not stated in source metadata",
        "source_url": source_url,
        "source_query": f"{source_name}, Dattam Labs AWS Open Data, CC BY 4.0",
    }
    row["case_id"] = stable_case_id(row)
    return row


def import_sc_year(year: int, rows: dict, target: int, per_crime_limit: int, max_files: int) -> None:
    url = f"{SC_BUCKET}/metadata/tar/year={year}/metadata.tar"
    raw = fetch(url, timeout=120)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for index, member in enumerate(archive.getmembers()):
            if len(rows) >= target:
                return
            if index >= max_files:
                return
            if not member.isfile() or not member.name.endswith(".json"):
                continue
            obj = json.loads(archive.extractfile(member).read().decode("utf-8", errors="replace"))
            row = row_from_metadata(obj, member.name, url, "Indian Supreme Court Judgments", year)
            add_row(rows, row, per_crime_limit)


def list_prefixes(url: str) -> list[str]:
    try:
        root = ET.fromstring(fetch(url, timeout=60))
        ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
        return [item.find("s:Prefix", ns).text for item in root.findall("s:CommonPrefixes", ns)]
    except Exception:
        return []


def import_hc_year(year: int, rows: dict, target: int, per_crime_limit: int, max_tars: int, max_files: int, parts_per_bench: int) -> None:
    courts = list_prefixes(f"{HC_BUCKET}/?list-type=2&prefix=metadata/tar/year={year}/&delimiter=/")
    downloaded = 0
    for court_prefix in courts:
        if len(rows) >= target or downloaded >= max_tars:
            return
        benches = list_prefixes(f"{HC_BUCKET}/?list-type=2&prefix={quote(court_prefix, safe='/=_')}&delimiter=/")
        for bench_prefix in benches:
            if len(rows) >= target or downloaded >= max_tars:
                return
            index_url = f"{HC_BUCKET}/{bench_prefix}metadata.index.json"
            try:
                index = json.loads(fetch(index_url, timeout=60).decode("utf-8"))
            except Exception:
                continue
            for part in index.get("parts", [])[:parts_per_bench]:
                if len(rows) >= target or downloaded >= max_tars:
                    return
                tar_url = f"{HC_BUCKET}/{bench_prefix}{part['name']}"
                try:
                    raw = fetch(tar_url, timeout=180)
                    mode = "r:gz" if part["name"].endswith(".gz") else "r:"
                    with tarfile.open(fileobj=io.BytesIO(raw), mode=mode) as archive:
                        for index, member in enumerate(archive.getmembers()):
                            if index >= max_files:
                                break
                            if not member.isfile() or not member.name.endswith(".json"):
                                continue
                            obj = json.loads(archive.extractfile(member).read().decode("utf-8", errors="replace"))
                            row = row_from_metadata(obj, member.name, tar_url, "Indian High Court Judgments", year)
                            add_row(rows, row, per_crime_limit)
                    downloaded += 1
                except Exception:
                    continue


def add_row(rows: dict, row: dict | None, per_crime_limit: int) -> None:
    if not row:
        return
    crime_count = sum(1 for item in rows.values() if item["crime_type"] == row["crime_type"])
    if crime_count >= per_crime_limit:
        return
    key = (row["case_name"].lower(), row["court"].lower(), row["year"])
    rows[key] = row


def write_rows(rows: dict) -> int:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(rows.values(), key=lambda row: (row["crime_type"], row["year"], row["case_name"]))
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(ordered)
    return len(ordered)


def load_existing() -> dict:
    if not OUTPUT.exists():
        return {}
    with OUTPUT.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = {}
        for row in csv.DictReader(handle):
            row["case_id"] = stable_case_id(row)
            key = (row["case_name"].lower(), row["court"].lower(), row["year"])
            rows[key] = row
        return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Import classified Indian judgments from Dattam Labs AWS Open Data.")
    parser.add_argument("--target", type=int, default=3000)
    parser.add_argument("--per-crime-limit", type=int, default=150)
    parser.add_argument("--years", nargs="*", type=int, default=[2024, 2023, 2022, 2021, 2020])
    parser.add_argument("--max-high-court-tars", type=int, default=3)
    parser.add_argument("--max-files-per-tar", type=int, default=2500)
    parser.add_argument("--high-court-parts-per-bench", type=int, default=1)
    parser.add_argument("--skip-high-court", action="store_true")
    parser.add_argument("--normalize-only", action="store_true")
    args = parser.parse_args()

    rows: dict = load_existing()
    if rows:
        print(f"Loaded {len(rows)} existing AWS rows")
    if args.normalize_only:
        count = write_rows(rows)
        print(f"Normalized stable IDs for {count} AWS Open Data judgment records at {OUTPUT}")
        return
    for year in args.years:
        try:
            import_sc_year(year, rows, args.target, args.per_crime_limit, args.max_files_per_tar)
            write_rows(rows)
            print(f"After Supreme Court {year}: {len(rows)} rows")
        except Exception as exc:
            print(f"Skipped Supreme Court year {year}: {exc}")
    if not args.skip_high_court and len(rows) < args.target:
        for year in args.years[:2]:
            import_hc_year(year, rows, args.target, args.per_crime_limit, args.max_high_court_tars, args.max_files_per_tar, args.high_court_parts_per_bench)
            write_rows(rows)
            print(f"After High Court {year}: {len(rows)} rows")
            if len(rows) >= args.target:
                break
    count = write_rows(rows)
    print(f"Wrote {count} AWS Open Data judgment records to {OUTPUT}")


if __name__ == "__main__":
    main()

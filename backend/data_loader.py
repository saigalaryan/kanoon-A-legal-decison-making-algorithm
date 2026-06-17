from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from config import MIN_CASES_IN_DATABASE
from exceptions import DataNotFoundError

NCRB_SOURCE = "https://ncrb.gov.in/crime-in-india-year-wise.html"
IPC_SOURCE = "official India Code / verified legal source CSV supplied by user"
CASES_SOURCE = "verified court records and clearly labeled demo coverage CSV supplied by user"
POLICE_SOURCE = "https://data.gov.in"

NCRB_COLUMNS = [
    "year", "state", "city", "crime_type", "ipc_section", "cases_registered",
    "cases_chargesheeted", "cases_convicted", "victims_male", "victims_female", "victims_children",
]
IPC_COLUMNS = ["section_number", "title", "description", "punishment", "bailable", "cognizable", "triable_by", "category"]
CASE_COLUMNS = [
    "case_id", "case_name", "year", "court", "state", "crime_type", "ipc_sections",
    "summary", "outcome", "significance", "victim_details", "accused_details",
]
OPTIONAL_CASE_COLUMNS = ["source_url", "source_query"]
STRICT_CASE_COLUMNS = ["case_id", "case_name", "year", "court", "state", "crime_type", "ipc_sections", "summary"]
DESCRIPTIVE_CASE_COLUMNS = ["outcome", "significance", "victim_details", "accused_details"]
POLICE_COLUMNS = ["station_id", "name", "city", "state", "latitude", "longitude", "phone", "address", "jurisdiction_area"]

REQUIRED_LEGAL_SECTIONS = {
    "147", "148", "149", "186", "20", "21", "22", "25", "27", "279", "302", "304", "304A", "304B", "307", "326A", "326B", "337", "338", "353", "354", "354A", "354B", "354C", "354D", "363", "364", "376", "376A",
    "376B", "376C", "376D", "379", "380", "384", "392", "395", "406", "420", "426", "498A", "503",
    "506", "509", "43", "66", "66B", "66C", "66D", "66E", "66F", "67", "67A", "72", "72A",
    "3", "4", "5", "6", "7", "8", "11", "12", "441", "447", "448", "SC/ST Act",
}


class DataLoader:
    def _require_columns(self, df: pd.DataFrame, required: Iterable[str], path: Path, source: str) -> None:
        missing = [column for column in required if column not in df.columns]
        if missing:
            raise DataNotFoundError(str(path), f"{source}. Missing columns: {', '.join(missing)}")
        if df.empty:
            raise DataNotFoundError(str(path), source)

    def load_ncrb_data(self, path: str | Path) -> pd.DataFrame:
        base = Path(path)
        files = [p for p in base.glob("*") if p.suffix.lower() in {".csv", ".xlsx", ".xls"}]
        if not files:
            raise DataNotFoundError(str(base), NCRB_SOURCE)
        frames = []
        for file in files:
            frame = pd.read_csv(file) if file.suffix.lower() == ".csv" else pd.read_excel(file)
            self._require_columns(frame, NCRB_COLUMNS, file, NCRB_SOURCE)
            frames.append(frame[NCRB_COLUMNS])
        df = pd.concat(frames, ignore_index=True)
        df["state"] = df["state"].astype(str).str.strip().str.title()
        df["city"] = df["city"].fillna("").astype(str).str.strip().str.title()
        df["year"] = pd.to_numeric(df["year"], errors="raise").astype(int)
        numeric = [c for c in NCRB_COLUMNS if c.startswith("cases_") or c.startswith("victims_")]
        for column in numeric:
            df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")
        return df

    def load_ipc_sections(self, path: str | Path) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DataNotFoundError(str(csv_path), IPC_SOURCE)
        df = pd.read_csv(csv_path, dtype=str).fillna("")
        self._require_columns(df, IPC_COLUMNS, csv_path, IPC_SOURCE)
        present = set(df["section_number"].astype(str).str.strip())
        missing = sorted(REQUIRED_LEGAL_SECTIONS - present)
        if missing:
            raise DataNotFoundError(str(csv_path), f"{IPC_SOURCE}. Missing required sections: {', '.join(missing)}")
        for column in IPC_COLUMNS:
            if (df[column].astype(str).str.strip() == "").any():
                raise DataNotFoundError(str(csv_path), f"{IPC_SOURCE}. Blank values detected in {column}")
        return df

    def load_landmark_cases(self, path: str | Path) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DataNotFoundError(str(csv_path), CASES_SOURCE)
        files = sorted(csv_path.parent.glob("*.csv")) if csv_path.is_file() else sorted(csv_path.glob("*.csv"))
        if not files:
            raise DataNotFoundError(str(csv_path), CASES_SOURCE)
        frames = []
        for file in files:
            frame = pd.read_csv(file, dtype=str).fillna("")
            missing = [column for column in CASE_COLUMNS if column not in frame.columns]
            if missing:
                raise DataNotFoundError(str(file), f"{CASES_SOURCE}. Missing columns: {', '.join(missing)}")
            if frame.empty:
                continue
            for optional in OPTIONAL_CASE_COLUMNS:
                if optional not in frame.columns:
                    frame[optional] = ""
            for column in DESCRIPTIVE_CASE_COLUMNS:
                frame[column] = frame[column].mask(frame[column].astype(str).str.strip() == "", "Not stated in source data")
            frames.append(frame[CASE_COLUMNS + OPTIONAL_CASE_COLUMNS])
        if not frames:
            raise DataNotFoundError(str(csv_path), CASES_SOURCE)
        df = pd.concat(frames, ignore_index=True).drop_duplicates(subset=["case_id"])
        if len(df) < MIN_CASES_IN_DATABASE:
            raise DataNotFoundError(
                str(csv_path),
                f"{CASES_SOURCE}. At least {MIN_CASES_IN_DATABASE} case records are required. "
                f"Run: python case_database.py import-indian-kanoon --target {MIN_CASES_IN_DATABASE}",
            )
        for column in STRICT_CASE_COLUMNS:
            if (df[column].astype(str).str.strip() == "").any():
                raise DataNotFoundError(str(csv_path), f"{CASES_SOURCE}. Blank values detected in {column}")
        df["year"] = pd.to_numeric(df["year"], errors="raise").astype(int)
        return df

    def load_police_stations(self, path: str | Path) -> pd.DataFrame:
        csv_path = Path(path)
        if not csv_path.exists():
            raise DataNotFoundError(str(csv_path), POLICE_SOURCE)
        df = pd.read_csv(csv_path, dtype=str).fillna("")
        self._require_columns(df, POLICE_COLUMNS, csv_path, POLICE_SOURCE)
        df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
        df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
        if df[["latitude", "longitude"]].isna().any().any():
            raise DataNotFoundError(str(csv_path), f"{POLICE_SOURCE}. Invalid latitude/longitude values.")
        return df

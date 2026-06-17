from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
ENV_FILE = BACKEND_DIR / ".env"
if not ENV_FILE.exists():
    ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE if ENV_FILE.exists() else None)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE if ENV_FILE.exists() else None, env_file_encoding="utf-8", extra="ignore")

    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field(default="openrouter/free", alias="OPENROUTER_MODEL")
    indian_kanoon_api_key: str = Field(default="", alias="INDIAN_KANOON_API_KEY")
    twilio_account_sid: str = Field(default="", alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(default="", alias="TWILIO_AUTH_TOKEN")
    twilio_sms_from: str = Field(default="", alias="TWILIO_SMS_FROM")
    chroma_persist_path: Path = Field(default=Path("./chroma_db"), alias="CHROMA_PERSIST_PATH")
    sqlite_db_path: Path = Field(default=Path("./kanoon.db"), alias="SQLITE_DB_PATH")
    ncrb_data_path: Path = Field(default=Path("./datasets/ncrb/"), alias="NCRB_DATA_PATH")
    ipc_data_path: Path = Field(default=Path("./datasets/ipc/ipc_sections.csv"), alias="IPC_DATA_PATH")
    cases_data_path: Path = Field(default=Path("./datasets/cases/landmark_cases.csv"), alias="CASES_DATA_PATH")
    police_stations_path: Path = Field(default=Path("./datasets/locations/police_stations.csv"), alias="POLICE_STATIONS_PATH")
    max_similar_cases: int = Field(default=15, alias="MAX_SIMILAR_CASES", ge=1, le=50)
    min_cases_in_database: int = Field(default=3500, alias="MIN_CASES_IN_DATABASE", ge=1)
    rate_limit_per_minute: int = Field(default=30, alias="RATE_LIMIT_PER_MINUTE", ge=1, le=120)
    cors_origins_raw: str = Field(
        default=(
            "http://localhost:5173,"
            "http://127.0.0.1:5173,"
            "http://localhost:5180,"
            "http://127.0.0.1:5180"
        ),
        alias="CORS_ORIGINS",
    )

    @property
    def cors_origins(self) -> List[str]:
        return [item.strip() for item in self.cors_origins_raw.split(",") if item.strip()]

    def validate_runtime(self) -> None:
        missing = []
        for env_name, value in {
            "OPENROUTER_API_KEY": self.openrouter_api_key,
            "INDIAN_KANOON_API_KEY": self.indian_kanoon_api_key,
        }.items():
            if not value:
                missing.append(env_name)
        if missing:
            joined = ", ".join(missing)
            raise RuntimeError(f"Missing required environment variable(s): {joined}. Copy .env.example to .env and fill them.")

    def require_openrouter(self) -> None:
        if not self.openrouter_api_key:
            raise RuntimeError("OPENROUTER_API_KEY is required for AI analysis. Add it to .env.")

    def require_indian_kanoon(self) -> None:
        if not self.indian_kanoon_api_key:
            raise RuntimeError("INDIAN_KANOON_API_KEY is required for Indian Kanoon search/import. Add it to .env.")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

OPENROUTER_API_KEY = settings.openrouter_api_key
OPENROUTER_MODEL = settings.openrouter_model
INDIAN_KANOON_API_KEY = settings.indian_kanoon_api_key
CHROMA_PATH = settings.chroma_persist_path
SQLITE_DB_PATH = settings.sqlite_db_path
NCRB_DATA_PATH = settings.ncrb_data_path
IPC_DATA_PATH = settings.ipc_data_path
CASES_DATA_PATH = settings.cases_data_path
POLICE_STATIONS_PATH = settings.police_stations_path
MAX_SIMILAR_CASES = settings.max_similar_cases
MIN_CASES_IN_DATABASE = settings.min_cases_in_database

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    description: str = Field(..., min_length=50, max_length=2000)
    language: str = "en"
    crime_type: Optional[str] = None
    location_state: Optional[str] = None
    location_city: Optional[str] = None
    audio_base64: Optional[str] = None


class CaseResult(BaseModel):
    case_id: str
    case_name: str
    year: int
    court: str
    state: str
    crime_type: str
    ipc_sections: List[str]
    summary: str
    outcome: str
    significance: str
    similarity: float = Field(ge=0.0, le=1.0)
    source_url: Optional[str] = None


class CrimeStatistics(BaseModel):
    source: str = "NCRB, Government of India"
    total_cases_registered: int = 0
    total_cases_chargesheeted: int = 0
    total_cases_convicted: int = 0
    conviction_rate: float = 0.0
    yearwise: List[Dict[str, Any]] = []
    top_states: List[Dict[str, Any]] = []


class EmergencyContacts(BaseModel):
    police: str = "100"
    women: str = "1091"
    cyber: str = "1930"
    child: str = "1098"
    emergency: str = "112"


class AnalyzeResponse(BaseModel):
    is_crime: bool
    crime_type: str
    ipc_sections: List[str]
    ipc_descriptions: List[str]
    severity: str
    confidence: float = Field(ge=0.0, le=1.0)
    legal_analysis: str
    similar_cases: List[CaseResult]
    statistics: CrimeStatistics
    dos: List[str]
    donts: List[str]
    time_sensitive_actions: List[str]
    evidence_to_preserve: List[str]
    applicable_rights: List[str]
    expected_process: str
    typical_punishment: str
    bail_information: str
    emergency_contacts: EmergencyContacts
    session_id: str
    analysis_id: str
    pdf_url: str

    @field_validator("severity")
    @classmethod
    def valid_severity(cls, value: str) -> str:
        allowed = {"minor", "moderate", "serious", "heinous"}
        if value not in allowed:
            raise ValueError(f"severity must be one of {sorted(allowed)}")
        return value


class LawyerResponse(BaseModel):
    id: str
    name: str
    city: str
    state: str
    specialization: str
    phone: str
    email: str
    bar_council_id: str
    years_experience: int
    languages_spoken: List[str]
    source_url: Optional[str] = None
    source_type: str = "Verified legal aid access"

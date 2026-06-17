from __future__ import annotations

import json
import time
from typing import Any, Dict, List
from uuid import uuid4

import pandas as pd
import requests

from advice_engine import AdviceEngine
from case_matcher import CaseMatcher
from classifier import CrimeClassifier
from config import CHROMA_PATH, IPC_DATA_PATH, NCRB_DATA_PATH, OPENROUTER_API_KEY, OPENROUTER_MODEL
from data_loader import DataLoader
from schemas import AnalyzeRequest, AnalyzeResponse, CrimeStatistics, EmergencyContacts
from translation_engine import TranslationEngine
from vector_store import VectorStore

SYSTEM_PROMPT = """You are KANOON, an expert Indian criminal law assistant.
You have deep knowledge of IPC, CrPC, IT Act, POCSO, and all Indian criminal statutes.
Respond ONLY with a valid JSON object with exactly these fields:
{"is_crime": boolean, "crime_type": "exact crime category name", "ipc_sections": ["applicable section numbers"], "ipc_descriptions": ["corresponding section titles"], "severity": "minor|moderate|serious|heinous", "confidence": float, "legal_analysis": "2-3 sentence precise legal analysis", "dos": ["minimum 7 concrete legal action items"], "donts": ["minimum 5 things victim must NOT do"], "time_sensitive_actions": ["actions needed within 24 hours"], "evidence_to_preserve": ["list of evidence types to save"], "applicable_rights": ["victim legal rights with sections"], "expected_process": "what happens after filing FIR", "typical_punishment": "punishment range for this crime", "bail_information": "bailable or non-bailable with reason"}
Base analysis strictly on Indian law. Never invent case details. Prioritize victim safety above all else. If unsure state it honestly."""


class KanoonRAGPipeline:
    def __init__(self):
        from config import settings
        settings.require_openrouter()
        self.store = VectorStore(CHROMA_PATH)
        self.matcher = CaseMatcher()
        self.classifier = CrimeClassifier()
        self.translator = TranslationEngine()
        self.loader = DataLoader()
        self.advice = AdviceEngine()

    def _ncrb_stats(self, crime_type: str) -> CrimeStatistics:
        df = self.loader.load_ncrb_data(NCRB_DATA_PATH)
        filtered = df[df["crime_type"].str.contains(crime_type, case=False, na=False)]
        if filtered.empty:
            filtered = df
        registered = int(filtered["cases_registered"].sum(skipna=True))
        chargesheeted = int(filtered["cases_chargesheeted"].sum(skipna=True))
        convicted = int(filtered["cases_convicted"].sum(skipna=True))
        conviction_rate = round((convicted / chargesheeted) * 100, 2) if chargesheeted else 0.0
        yearwise = filtered.groupby("year", as_index=False)[["cases_registered", "cases_chargesheeted", "cases_convicted"]].sum().to_dict("records")
        top_states = filtered.groupby("state", as_index=False)["cases_registered"].sum().sort_values("cases_registered", ascending=False).head(5).to_dict("records")
        return CrimeStatistics(
            total_cases_registered=registered,
            total_cases_chargesheeted=chargesheeted,
            total_cases_convicted=convicted,
            conviction_rate=conviction_rate,
            yearwise=yearwise,
            top_states=top_states,
        )

    def _ipc_matches(self, description: str) -> List[Dict[str, Any]]:
        result = self.store.query("ipc_sections", description, n_results=10)
        return result.get("metadatas", [[]])[0]

    def _call_openrouter(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        last_error = None
        for attempt in range(3):
            try:
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "http://localhost:5173",
                        "X-Title": "KANOON Legal Assistant",
                    },
                    json={
                        "model": OPENROUTER_MODEL,
                        "messages": [
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                        ],
                        "max_tokens": 1800,
                        "temperature": 0,
                        "response_format": {"type": "json_object"},
                    },
                    timeout=(10, 60),
                )
                response.raise_for_status()
                data = response.json()
                text = data["choices"][0]["message"]["content"]
                return json.loads(text)
            except Exception as exc:
                last_error = exc
                time.sleep(2**attempt)
        raise RuntimeError(f"OpenRouter analysis failed after retries: {last_error}")

    def analyze_crime(self, request: AnalyzeRequest, session_id: str | None = None) -> AnalyzeResponse:
        target_language = self.translator.response_language(request.description, request.language)
        source_language = self.translator.detect_language(request.description)
        if source_language == "en":
            english = request.description
        else:
            english = self.translator.translate_to_english(request.description, source_language)
        ipc_matches = self._ipc_matches(english)
        classification = self.classifier.classify(None, english)
        if request.crime_type:
            classification["crime_type"] = request.crime_type
            classification["confidence"] = max(float(classification.get("confidence", 0.0)), 0.9)
        similar_cases = self.matcher.similar_cases(english, str(classification["crime_type"]))
        stats = self._ncrb_stats(str(classification["crime_type"]))
        prompt_payload = {
            "description": english,
            "classifier": classification,
            "similar_cases": [case.model_dump() for case in similar_cases],
            "ipc_matches": ipc_matches,
            "ncrb_statistics": stats.model_dump(),
        }
        ai = self._call_openrouter(prompt_payload)
        fallback = self.advice.for_case(
            str(ai.get("crime_type", classification["crime_type"])),
            english,
        )
        for key, value in fallback.items():
            ai.setdefault(key, value)
        ai["dos"] = fallback["dos"]
        ai["donts"] = fallback["donts"]
        ai["time_sensitive_actions"] = fallback["time_sensitive_actions"]
        ai["evidence_to_preserve"] = fallback["evidence_to_preserve"]
        ai["applicable_rights"] = fallback["applicable_rights"]
        ai["expected_process"] = fallback["expected_process"]
        response = AnalyzeResponse(
            is_crime=bool(ai["is_crime"]),
            crime_type=str(ai["crime_type"]),
            ipc_sections=[str(x) for x in ai["ipc_sections"]],
            ipc_descriptions=[str(x) for x in ai["ipc_descriptions"]],
            severity=str(ai["severity"]),
            confidence=float(ai["confidence"]),
            legal_analysis=str(ai["legal_analysis"]),
            similar_cases=similar_cases,
            statistics=stats,
            dos=list(ai["dos"]),
            donts=list(ai["donts"]),
            time_sensitive_actions=list(ai["time_sensitive_actions"]),
            evidence_to_preserve=list(ai["evidence_to_preserve"]),
            applicable_rights=list(ai["applicable_rights"]),
            expected_process=str(ai["expected_process"]),
            typical_punishment=str(ai["typical_punishment"]),
            bail_information=str(ai["bail_information"]),
            emergency_contacts=EmergencyContacts(),
            session_id=session_id or str(uuid4()),
            analysis_id=str(uuid4()),
            pdf_url="",
        )
        response.pdf_url = f"/api/generate-pdf?session_id={response.session_id}"
        if target_language != "en":
            response = self.translator.translate_response(response, target_language)
        return response

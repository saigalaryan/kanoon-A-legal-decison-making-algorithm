from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import List, Optional

from models import Analysis, Session, SessionLocal, init_db
from schemas import AnalyzeResponse


class SessionManager:
    def __init__(self):
        init_db()

    def get_or_create(self, session_id: Optional[str], language: str) -> Session:
        with SessionLocal() as db:
            session = db.get(Session, session_id) if session_id else None
            if not session:
                session = Session(language=language)
                db.add(session)
                db.commit()
                db.refresh(session)
            return session

    def save_analysis(self, session_id: str, description: str, response: AnalyzeResponse) -> str:
        with SessionLocal() as db:
            session = db.get(Session, session_id)
            if not session:
                session = Session(id=session_id, language="en")
                db.add(session)
            analysis = Analysis(
                id=response.analysis_id,
                session_id=session_id,
                description=description,
                crime_type=response.crime_type,
                ipc_sections=",".join(response.ipc_sections),
                confidence=response.confidence,
                is_crime=1 if response.is_crime else 0,
                result_json=response.model_dump_json(),
                language=session.language,
            )
            session.last_active = datetime.now(timezone.utc)
            session.total_analyses += 1
            db.add(analysis)
            db.commit()
            return analysis.id

    def history(self, session_id: str) -> List[dict]:
        with SessionLocal() as db:
            rows = db.query(Analysis).filter(Analysis.session_id == session_id).order_by(Analysis.created_at.desc()).all()
            return [json.loads(row.result_json) for row in rows]

    def last_analysis(self, session_id: str) -> AnalyzeResponse:
        with SessionLocal() as db:
            row = db.query(Analysis).filter(Analysis.session_id == session_id).order_by(Analysis.created_at.desc()).first()
            if not row:
                raise ValueError("No analysis found for this session.")
            return AnalyzeResponse.model_validate_json(row.result_json)

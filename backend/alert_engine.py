from __future__ import annotations

from twilio.rest import Client

from config import settings
from models import AlertSent, SessionLocal, init_db
from schemas import AnalyzeResponse
from translation_engine import TranslationEngine


class AlertEngine:
    def __init__(self):
        init_db()
        self.translator = TranslationEngine()

    def _client(self) -> Client:
        return Client(settings.twilio_account_sid, settings.twilio_auth_token)

    def _log(self, session_id: str, phone: str, channel: str, status: str) -> None:
        with SessionLocal() as db:
            db.add(AlertSent(session_id=session_id, phone=phone, channel=channel, status=status))
            db.commit()

    def send_sms(self, phone: str, summary: str, language: str) -> bool:
        body = summary[:157] + "..." if len(summary) > 160 else summary
        if language != "en":
            body = self.translator.translate_from_english(body, language)
        sent = self._client().messages.create(from_=settings.twilio_sms_from, to=phone, body=body[:160])
        self._log("", phone, "sms", sent.status)
        return sent.error_code is None

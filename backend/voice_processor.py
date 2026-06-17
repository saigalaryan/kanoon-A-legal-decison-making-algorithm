from __future__ import annotations

import base64
import io

import speech_recognition as sr
from pydub import AudioSegment

from exceptions import VoiceProcessingError


class VoiceProcessor:
    LANGUAGE_MAP = {
        "en": "en-IN", "hi": "hi-IN", "mr": "mr-IN", "ta": "ta-IN", "te": "te-IN", "bn": "bn-IN",
        "gu": "gu-IN", "kn": "kn-IN", "ml": "ml-IN", "pa": "pa-IN", "ur": "ur-IN",
    }

    def transcribe(self, audio_base64: str, language: str) -> dict:
        try:
            raw = base64.b64decode(audio_base64.split(",")[-1], validate=True)
            audio = AudioSegment.from_file(io.BytesIO(raw))
            wav = io.BytesIO()
            audio.export(wav, format="wav")
            wav.seek(0)
            recognizer = sr.Recognizer()
            with sr.AudioFile(wav) as source:
                data = recognizer.record(source)
            text = recognizer.recognize_google(data, language=self.LANGUAGE_MAP.get(language, "en-IN"))
            return {"text": text, "language": language, "confidence": 0.85}
        except Exception as exc:
            raise VoiceProcessingError(f"Audio transcription failed: {exc}") from exc

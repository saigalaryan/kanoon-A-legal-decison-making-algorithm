from __future__ import annotations

from fastapi import HTTPException, status


class KanoonError(Exception):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    code = "kanoon_error"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

    def as_http(self) -> HTTPException:
        return HTTPException(status_code=self.status_code, detail={"code": self.code, "message": self.message})


class DataNotFoundError(KanoonError):
    status_code = status.HTTP_424_FAILED_DEPENDENCY
    code = "data_not_found"

    def __init__(self, path: str, source: str):
        super().__init__(
            f"Required real data was not found at {path}. Download the official data from {source}, "
            f"place it in the configured path, and run python ingest_real_data.py. KANOON never invents data."
        )


class TranslationError(KanoonError):
    status_code = status.HTTP_502_BAD_GATEWAY
    code = "translation_failed"


class VoiceProcessingError(KanoonError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    code = "voice_processing_failed"


class APIRateLimitError(KanoonError):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    code = "api_rate_limited"


class EmbeddingError(KanoonError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    code = "embedding_failed"


class ConfigurationError(KanoonError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    code = "configuration_error"

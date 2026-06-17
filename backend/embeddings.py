from __future__ import annotations

from functools import lru_cache
from typing import Iterable, List

from sentence_transformers import SentenceTransformer

from exceptions import EmbeddingError


@lru_cache
def get_embedding_model() -> SentenceTransformer:
    try:
        return SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
    except TypeError:
        return SentenceTransformer("all-MiniLM-L6-v2")
    except Exception as exc:
        try:
            return SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as online_exc:
            raise EmbeddingError(f"Could not load sentence-transformers model all-MiniLM-L6-v2: {online_exc}") from exc


def embed_texts(texts: Iterable[str]) -> List[List[float]]:
    try:
        model = get_embedding_model()
        return model.encode(list(texts), normalize_embeddings=True).tolist()
    except EmbeddingError:
        raise
    except Exception as exc:
        raise EmbeddingError(f"Embedding operation failed: {exc}") from exc

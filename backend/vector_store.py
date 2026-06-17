from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import chromadb

from config import CHROMA_PATH
from embeddings import embed_texts
from exceptions import EmbeddingError


class VectorStore:
    def __init__(self, path: str | Path = CHROMA_PATH):
        try:
            self.client = chromadb.PersistentClient(path=str(path))
        except Exception as exc:
            raise EmbeddingError(f"Could not open ChromaDB at {path}: {exc}") from exc

    def collection(self, name: str):
        try:
            return self.client.get_or_create_collection(name=name)
        except Exception as exc:
            raise EmbeddingError(f"Could not open Chroma collection {name}: {exc}") from exc

    def upsert(self, collection_name: str, ids: List[str], documents: List[str], metadatas: List[Dict[str, Any]]) -> None:
        collection = self.collection(collection_name)
        batch_size = 500
        for start in range(0, len(ids), batch_size):
            end = start + batch_size
            batch_documents = documents[start:end]
            embeddings = embed_texts(batch_documents)
            collection.upsert(
                ids=ids[start:end],
                documents=batch_documents,
                metadatas=metadatas[start:end],
                embeddings=embeddings,
            )

    def query(self, collection_name: str, text: str, n_results: int = 10) -> Dict[str, Any]:
        embeddings = embed_texts([text])
        return self.collection(collection_name).query(query_embeddings=embeddings, n_results=n_results, include=["documents", "metadatas", "distances"])

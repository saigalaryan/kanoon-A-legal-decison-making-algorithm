from __future__ import annotations

from typing import List

from config import MAX_SIMILAR_CASES
from schemas import CaseResult
from vector_store import VectorStore


def _source_rank(case: CaseResult) -> int:
    case_id = (case.case_id or "").lower()
    source_url = (case.source_url or "").lower()
    if case_id.startswith("aws-") or "amazonaws.com" in source_url:
        return 5
    if case_id.startswith("curated-") or "indiankanoon.org" in source_url:
        return 4
    if case_id.startswith("public-bail-"):
        return 3
    if case_id.startswith("demo-coverage-"):
        return 0
    return 2


def _case_key(case: CaseResult) -> tuple[str, str]:
    return (case.case_id.strip().lower(), case.case_name.strip().lower())


class CaseMatcher:
    def __init__(self):
        self.store = VectorStore()

    def similar_cases(self, description: str, crime_type: str | None = None, limit: int = MAX_SIMILAR_CASES) -> List[CaseResult]:
        result = self.store.query("cases", description, max(limit, MAX_SIMILAR_CASES))
        cases = []
        for metadata, distance in zip(result.get("metadatas", [[]])[0], result.get("distances", [[]])[0]):
            similarity = max(0.0, min(1.0, 1.0 - float(distance)))
            cases.append(CaseResult(
                case_id=metadata["case_id"],
                case_name=metadata["case_name"],
                year=int(metadata["year"]),
                court=metadata["court"],
                state=metadata["state"],
                crime_type=metadata["crime_type"],
                ipc_sections=[s.strip() for s in metadata["ipc_sections"].split(";") if s.strip()],
                summary=metadata["summary"],
                outcome=metadata["outcome"],
                significance=metadata["significance"],
                similarity=similarity,
                source_url=metadata.get("source_url") or f"https://indiankanoon.org/search/?formInput={metadata['case_name'].replace(' ', '+')}",
            ))
        if crime_type:
            try:
                from local_analysis import LocalAnalysisEngine
                cases.extend(LocalAnalysisEngine()._similar_cases(description, crime_type, max(limit * 2, 12)))
            except Exception:
                pass

        deduped: list[CaseResult] = []
        seen_ids = set()
        seen_names = set()
        for case in sorted(
            cases,
            key=lambda item: (
                item.crime_type.lower() == (crime_type or "").lower(),
                _source_rank(item),
                item.similarity,
                item.year,
            ),
            reverse=True,
        ):
            case_id, case_name = _case_key(case)
            if case_id and case_id in seen_ids:
                continue
            if case_name and case_name in seen_names:
                continue
            seen_ids.add(case_id)
            seen_names.add(case_name)
            deduped.append(case)
            if len(deduped) >= limit:
                break
        return deduped

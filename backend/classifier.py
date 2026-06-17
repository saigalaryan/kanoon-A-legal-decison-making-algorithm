from __future__ import annotations

from typing import Dict

from local_analysis import SECTION_BY_CRIME, _keyword_score, _priority_crime


class CrimeClassifier:
    CRIME_CATEGORIES = list(SECTION_BY_CRIME.keys())

    def classify(self, description_embedding, description_text: str) -> Dict[str, object]:
        text = description_text or ""
        priority = _priority_crime(text)
        if priority:
            crime_type, confidence = priority
        else:
            scored = [(crime, _keyword_score(text, words)) for crime, words in self._keywords().items()]
            crime_type, score = max(scored, key=lambda item: item[1])
            confidence = min(0.95, 0.45 + score * 0.12) if score else 0.35
            if score == 0:
                crime_type = "Unknown"
        if crime_type == "Fraud" and "Fraud" not in SECTION_BY_CRIME:
            crime_type = "Cheating and Fraud"
        return {
            "crime_type": crime_type,
            "ipc_sections": SECTION_BY_CRIME.get(crime_type, []),
            "confidence": confidence,
        }

    def _keywords(self):
        from local_analysis import KEYWORDS
        return KEYWORDS

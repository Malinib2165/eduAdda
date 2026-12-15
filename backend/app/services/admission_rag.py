from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List

STOP_WORDS = {
    "about", "after", "before", "could", "course", "courses", "college", "colleges",
    "does", "from", "have", "into", "need", "please", "should", "that", "their",
    "there", "these", "this", "what", "when", "where", "which", "with", "would",
}


def _tokens(value: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9]+", (value or "").lower())
        if len(token) > 2 and token not in STOP_WORDS
    }


def retrieve_admission_sources(query: str, documents: Iterable[Any], limit: int = 4) -> List[Dict[str, Any]]:
    """Return high-overlap passages from admin-uploaded, year-tagged source documents."""
    query_terms = _tokens(query)
    if not query_terms:
        return []

    candidates: List[Dict[str, Any]] = []
    for document in documents:
        sections = [section.strip() for section in re.split(r"\n\s*\n", document.content or "") if section.strip()]
        for section in sections:
            section_terms = _tokens(section)
            overlap = query_terms & section_terms
            if not overlap:
                continue
            score = len(overlap) / len(query_terms)
            title_terms = _tokens(document.title)
            score += 0.12 * len(query_terms & title_terms) / len(query_terms)
            if document.institution and document.institution.lower() in query.lower():
                score += 0.2
            if score < 0.18:
                continue
            candidates.append({
                "title": document.title,
                "institution": document.institution or "",
                "category": document.category or "admission",
                "academic_year": document.academic_year or "",
                "url": document.source_url or "",
                "filename": document.filename,
                "snippet": section[:1800],
                "confidence": round(min(score, 1.0), 3),
            })

    candidates.sort(key=lambda item: item["confidence"], reverse=True)
    return candidates[:limit]

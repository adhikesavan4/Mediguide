"""Python-based educational symptom information and matching engine."""

import re
import sqlite3
from dataclasses import dataclass, field


EMERGENCY_KEYWORDS = {
    "chest pain",
    "chest pressure",
    "chest tightness",
    "shortness of breath",
    "difficulty breathing",
    "breathless",
    "can't breathe",
    "cannot breathe",
    "fainting",
    "unconscious",
    "severe bleeding",
    "slurred speech",
    "sudden weakness",
    "suicidal",
    "seizure",
}


@dataclass
class ConditionMatch:
    """Represents an educational health information match."""

    condition_name: str
    category: str
    summary: str
    matched_items: list[str]
    score: float
    relevance_label: str
    when_to_see_doctor: str
    self_care_tips: str
    recommended_specialist: str
    disclaimer: str


@dataclass
class SymptomAnalysisResult:
    """Structured output from the educational symptom checker."""

    selected_symptoms: list[str]
    free_text: str
    emergency_warning: bool
    emergency_reasons: list[str] = field(default_factory=list)
    matches: list[ConditionMatch] = field(default_factory=list)
    general_advice: str = ""
    disclaimer: str = (
        "Important Notice: MediGuide AI is an educational tool only. These results are NOT a "
        "medical diagnosis and do not replace evaluation by a qualified doctor."
    )


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def analyze_symptoms(
    conn: sqlite3.Connection,
    selected_symptoms: list[str],
    free_text: str = "",
) -> SymptomAnalysisResult:
    """Match user-entered and selected symptoms against educational Health_Information."""
    clean_selected = [s.strip() for s in selected_symptoms if s and s.strip()]
    normalized_text = _normalize(free_text)

    # Identify symptoms checked or mentioned in text
    all_symptoms_rows = conn.execute("SELECT name, is_emergency_flag FROM Symptoms").fetchall()
    emergency_reasons: list[str] = []

    selected_lower = {s.lower() for s in clean_selected}
    for row in all_symptoms_rows:
        sym_name = row["name"]
        if row["is_emergency_flag"] and (
            sym_name.lower() in selected_lower or sym_name.lower() in normalized_text
        ):
            emergency_reasons.append(sym_name)

    for kw in EMERGENCY_KEYWORDS:
        if kw in normalized_text and kw not in [r.lower() for r in emergency_reasons]:
            emergency_reasons.append(f"Keyword mentioned: '{kw}'")

    # Score against Health_Information table
    info_rows = conn.execute("SELECT * FROM Health_Information").fetchall()
    matches: list[ConditionMatch] = []

    for row in info_rows:
        related_list = [x.strip() for x in row["related_symptoms"].split(",") if x.strip()]
        keyword_list = [x.strip().lower() for x in row["matched_keywords"].split(",") if x.strip()]

        matched_items: list[str] = []
        raw_score = 0.0

        for rel in related_list:
            rel_lower = rel.lower()
            if rel_lower in selected_lower:
                matched_items.append(rel)
                raw_score += 2.0
            elif rel_lower in normalized_text:
                matched_items.append(rel)
                raw_score += 1.5

        for kw in keyword_list:
            if kw and re.search(rf"\b{re.escape(kw)}\b", normalized_text):
                if kw not in [m.lower() for m in matched_items]:
                    matched_items.append(f"keyword: {kw}")
                raw_score += 1.2

        if raw_score > 0:
            max_possible = max(len(related_list) * 2.0, 4.0)
            normalized_score = min(round((raw_score / max_possible) * 100, 1), 95.0)
            if normalized_score >= 60:
                relevance = "Strong Educational Match"
            elif normalized_score >= 30:
                relevance = "Moderate Educational Match"
            else:
                relevance = "Possible General Overlap"

            matches.append(
                ConditionMatch(
                    condition_name=row["condition_name"],
                    category=row["category"],
                    summary=row["summary"],
                    matched_items=matched_items,
                    score=normalized_score,
                    relevance_label=relevance,
                    when_to_see_doctor=row["when_to_see_doctor"],
                    self_care_tips=row["self_care_tips"],
                    recommended_specialist=row["recommended_specialist"],
                    disclaimer=row["disclaimer"],
                )
            )

    matches.sort(key=lambda m: m.score, reverse=True)
    matches = matches[:4]

    if emergency_reasons:
        general_advice = (
            "One or more symptoms you entered can sometimes indicate an urgent medical condition. "
            "Please seek immediate evaluation from an emergency department or qualified physician."
        )
    elif matches:
        general_advice = (
            "Review the educational topics below, monitor how your symptoms change, and consult a "
            "qualified doctor for an accurate clinical evaluation."
        )
    else:
        general_advice = (
            "Your input did not strongly match the limited sample topics in our educational database. "
            "Please select symptoms from the list or consult a qualified General Physician for guidance."
        )

    return SymptomAnalysisResult(
        selected_symptoms=clean_selected,
        free_text=free_text.strip(),
        emergency_warning=bool(emergency_reasons),
        emergency_reasons=emergency_reasons,
        matches=matches,
        general_advice=general_advice,
    )

from __future__ import annotations

import re


from skyhire.utils import normalize_text

def _clean_line(s: str) -> str:
    return normalize_text(s)


def _dedupe_preserve_order(lines: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for line in lines:
        key = line.lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(line)
    return out


def ocr_json_to_text(payload: dict) -> str:
    """Convert the current OCR analyzer JSON into a single text blob.

    This is intentionally defensive: OCR output may have duplicated sections, empty fields,
    and noisy fragments.
    """

    cv_data = (payload or {}).get("cv_data")
    if not isinstance(cv_data, dict):
        raise ValueError("Missing 'cv_data' object")

    lines: list[str] = []

    def add(label: str, value: str | None):
        if not value:
            return
        value = _clean_line(str(value))
        if value:
            lines.append(f"{label}: {value}")

    add("NAME", cv_data.get("nom_complet"))
    add("TITLE", cv_data.get("intitule_poste"))

    contact = cv_data.get("contact")
    if isinstance(contact, dict):
        add("PHONE", contact.get("telephone"))
        add("EMAIL", contact.get("email"))
        add("ADDRESS", contact.get("adresse"))

    add("PROFILE", cv_data.get("profil"))

    experiences = cv_data.get("experiences")
    if isinstance(experiences, list):
        for exp in experiences:
            if not isinstance(exp, dict):
                continue
            add("EXPERIENCE", exp.get("poste"))
            add("COMPANY", exp.get("entreprise"))
            add("PERIOD", exp.get("periode"))
            details = exp.get("details")
            if isinstance(details, list):
                for d in details:
                    add("DETAIL", str(d))

    formations = cv_data.get("formations")
    if isinstance(formations, list):
        for f in formations:
            if not isinstance(f, dict):
                continue
            add("EDUCATION", f.get("diplome"))

    competences = cv_data.get("competences")
    if isinstance(competences, list):
        for c in competences:
            add("SKILL", str(c))

    langues = cv_data.get("langues")
    if isinstance(langues, list):
        for l in langues:
            if isinstance(l, dict):
                lang = l.get("langue")
                lvl = l.get("niveau")
                if lang and lvl:
                    add("LANG", f"{lang} ({lvl})")
                else:
                    add("LANG", lang or lvl)
            else:
                add("LANG", str(l))

    interests = cv_data.get("centres_interet")
    if isinstance(interests, list):
        for i in interests:
            add("INTEREST", str(i))

    cleaned = _dedupe_preserve_order([_clean_line(x) for x in lines if x])
    return "\n".join(cleaned).strip()

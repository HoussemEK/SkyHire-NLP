from __future__ import annotations

import re
from dataclasses import dataclass
from skyhire.utils import normalize_text as _norm

def _find_hits(text: str, phrases: list[str]) -> list[dict]:
    t = _norm(text)
    hits: list[dict] = []
    for p in phrases:
        p_norm = _norm(p)
        if not p_norm:
            continue
        if p_norm in t:
            hits.append({"phrase": p, "type": "substring"})
            continue
        # word-boundary regex for short phrases
        if len(p_norm) <= 30:
            pattern = r"\b" + re.escape(p_norm) + r"\b"
            if re.search(pattern, t):
                hits.append({"phrase": p, "type": "word"})
    return hits


def _extract_lang_levels(text: str) -> dict:
    t = _norm(text)
    out = {"english": 0, "french": 0, "other": 0}

    if re.search(r"\b(anglais|english)\b", t):
        out["english"] += 1
    if re.search(r"\b(francais|français|french)\b", t):
        out["french"] += 1

    # Common CEFR mentions
    if re.search(r"\b(c1|c2|b2)\b", t) and out["english"]:
        out["english"] += 1

    # crude: additional languages keyword
    if re.search(r"\b(arabic|arabe|spanish|espagnol|german|allemand|italian|italien)\b", t):
        out["other"] += 1

    return out


@dataclass(frozen=True)
class TrackConfig:
    name: str
    must_phrases: list[str]
    strong_phrases: list[str]
    weak_phrases: list[str]
    negative_phrases: list[str]


TRACKS: dict[str, TrackConfig] = {
    "cabin_crew": TrackConfig(
        name="cabin_crew",
        must_phrases=[
            "cabin crew",
            "flight attendant",
            "hôtesse",
            "steward",
        ],
        strong_phrases=[
            "inflight",
            "on board",
            "galley",
            "safety demonstration",
            "evacuation",
            "first aid",
            "crew resource management",
            "crm",
            "easa",
            "iata",
            "icao",
            "airport",
            "boarding",
            "check-in",
        ],
        weak_phrases=[
            "customer service",
            "hospitality",
            "sales",
            "service",
            "teamwork",
            "communication",
            "passenger",
        ],
        negative_phrases=[
            "software engineer",
            "développeur",
            "developer",
            "sql",
            "java",
            "python",
        ],
    ),
    "aviation_general": TrackConfig(
        name="aviation_general",
        must_phrases=[
            "aviation",
            "airline",
            "airport",
        ],
        strong_phrases=[
            "easa",
            "iata",
            "icao",
            "aircraft",
            "a320",
            "b737",
            "ground handling",
            "ramp",
            "dispatch",
            "operations",
        ],
        weak_phrases=[
            "safety",
            "security",
            "compliance",
            "customer",
            "team",
        ],
        negative_phrases=[
            "software engineer",
            "développement logiciel",
            "sql",
        ],
    ),
    "software_engineering": TrackConfig(
        name="software_engineering",
        must_phrases=["software", "developer", "engineer", "développeur", "ingénieur"],
        strong_phrases=["python", "java", "sql", "git", "api", "cloud", "docker"],
        weak_phrases=["agile", "scrum", "documentation", "testing"],
        negative_phrases=["cabin crew", "flight attendant", "aviation"],
    ),
}


def _score_track(text: str, cfg: TrackConfig, spacy_entities: list[str]) -> dict:
    must_hits = _find_hits(text, cfg.must_phrases)
    strong_hits = _find_hits(text, cfg.strong_phrases)
    weak_hits = _find_hits(text, cfg.weak_phrases)
    neg_hits = _find_hits(text, cfg.negative_phrases)

    # Include spaCy entity labels as weak supporting evidence when available
    # (This avoids hard-coding entity strings; we only reward the existence of relevant entity types.)
    ent_bonus = 0
    ent_evidence: list[dict] = []
    for ent_label in spacy_entities:
        if cfg.name in ("cabin_crew", "aviation_general") and ent_label.startswith("AVIATION"):
            ent_bonus += 2
            ent_evidence.append({"phrase": ent_label, "type": "spacy_label"})
        if cfg.name == "software_engineering" and ent_label == "SKILL":
            ent_bonus += 1
            ent_evidence.append({"phrase": ent_label, "type": "spacy_label"})

    # Base scoring
    score = 0
    score += min(30, len(must_hits) * 15)
    score += min(35, len(strong_hits) * 7)
    score += min(20, len(weak_hits) * 3)
    score += ent_bonus
    score -= min(20, len(neg_hits) * 6)

    score = max(0, min(100, score))

    evidence = {
        "must": must_hits,
        "strong": strong_hits,
        "weak": weak_hits,
        "negative": neg_hits,
        "spacy": ent_evidence,
    }

    return {
        "track": cfg.name,
        "score": score,
        "evidence": evidence,
    }


def _ocr_quality_confidence(text: str) -> float:
    # Heuristic: lots of garbage symbols => lower confidence
    if not text:
        return 0.0
    total = len(text)
    weird = len(re.findall(r"[^a-zA-Z0-9\s\n\-\.,;:'\"()\/\\@]", text))
    ratio = weird / max(1, total)
    conf = 1.0 - min(0.7, ratio * 3)
    # If extremely short, reduce confidence
    if total < 200:
        conf *= 0.7
    return max(0.1, min(1.0, conf))


def score_cv_multitrack(text: str, nlp=None) -> dict:
    spacy_entity_labels: list[str] = []
    if nlp is not None:
        try:
            doc = nlp(text)
            for ent in getattr(doc, "ents", []):
                if getattr(ent, "label_", None):
                    spacy_entity_labels.append(ent.label_)
        except Exception:
            spacy_entity_labels = []

    lang = _extract_lang_levels(text)
    confidence = _ocr_quality_confidence(text)

    per_track = []
    for cfg in TRACKS.values():
        per_track.append(_score_track(text, cfg, spacy_entity_labels))

    per_track_sorted = sorted(per_track, key=lambda x: x["score"], reverse=True)
    top = per_track_sorted[0] if per_track_sorted else {"track": "unknown", "score": 0}

    breakdown = {
        "language_signals": lang,
        "spacy_entity_labels_top": sorted(set(spacy_entity_labels))[:25],
    }

    return {
        "best_track": top["track"],
        "best_score": top["score"],
        "confidence": round(confidence, 3),
        "tracks": per_track_sorted,
        "breakdown": breakdown,
    }

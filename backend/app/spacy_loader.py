from __future__ import annotations

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def get_spacy_nlp():
    """Load the SkyHire NER pipeline.
    
    Checks locations in order:
    1. Direct path to assets/models/model-best
    2. Internal backend/models/spacy_ner/model-best
    3. Fallback to loaded library name
    """
    try:
        import spacy
    except Exception:
        return None

    # 1. Check relative to root/assets (standard prod/dev)
    # The API is in /app/backend/app/main.py, assets is at /app/assets
    root = Path(__file__).resolve().parents[2]
    model_paths = [
        root / "assets" / "models" / "model-best",
        root / "backend" / "models" / "spacy_ner" / "model-best",
        Path("./assets/models/model-best")
    ]

    for p in model_paths:
        if p.exists():
            try:
                return spacy.load(p.as_posix())
            except Exception:
                continue

    # 2. Fallback to standard library name if downloaded
    try:
        return spacy.load("en_core_web_md")
    except Exception:
        return None

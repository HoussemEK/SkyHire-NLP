from __future__ import annotations

import shutil
from pathlib import Path


def main():
    repo_root = Path(__file__).resolve().parents[2]

    source = repo_root / "Model Dev" / "models" / "spacy_ner" / "model-best"
    dest = repo_root / "cv_scoring_api" / "models" / "spacy_ner" / "model-best"

    if not source.exists():
        raise SystemExit(f"Source model not found: {source}")

    if dest.exists():
        shutil.rmtree(dest)

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, dest)

    print("Copied spaCy model:")
    print(f"  from: {source}")
    print(f"  to:   {dest}")


if __name__ == "__main__":
    main()

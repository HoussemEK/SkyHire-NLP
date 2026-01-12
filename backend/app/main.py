from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .normalize import ocr_json_to_text
from .scoring import score_cv_multitrack
from .spacy_loader import get_spacy_nlp


app = FastAPI(title="SkyHire CV Scoring API", version="0.1.0")


class ScoreRequest(BaseModel):
    text: str | None = Field(default=None, description="Raw CV text. If omitted, provide ocr_json.")
    ocr_json: dict | None = Field(
        default=None,
        description="OCR analyzer JSON payload (your Bilingual_CV_Analyzer format).",
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/score")
def score(req: ScoreRequest):
    if not req.text and not req.ocr_json:
        raise HTTPException(status_code=400, detail="Provide either 'text' or 'ocr_json'.")

    if req.text:
        text = req.text
    else:
        try:
            text = ocr_json_to_text(req.ocr_json or {})
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid ocr_json: {e}")

    nlp = get_spacy_nlp()
    result = score_cv_multitrack(text=text, nlp=nlp)
    return result

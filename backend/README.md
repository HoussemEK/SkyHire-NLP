# CV Scoring API (SkyHire)

This folder contains a standalone FastAPI service that:

- Receives OCR CV analyzer JSON (like `CV1_analyzed (1).json`)
- Normalizes it into text
- Scores the CV against multiple tracks (aviation/cabin crew/etc.)
- Returns an explainable score breakdown + evidence

## Setup

Create/activate a virtualenv, then:

```bash
pip install -r requirements.txt
```

## (Optional) Use the existing spaCy model

Your repo already contains a trained spaCy model under:

`Model Dev/models/spacy_ner/model-best/`

To copy it into this API folder (so the API can load it), run:

```bash
python tools/copy_spacy_model.py
```

This will populate:

`cv_scoring_api/models/spacy_ner/model-best/`

If the model is not present, the API will still run using rule-based extraction.

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

## Endpoints

- `GET /health`
- `POST /score`

### POST /score

Body can be either:

- The OCR analyzer JSON (your current format)
- Or `{ "text": "..." }`

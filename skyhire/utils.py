import re

# ============================================================
#                      REGEX PATTERNS
# ============================================================
EMAIL_REGEX = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
PHONE_REGEX = r"\b(\+?\d{1,3}[\s\-]?)?\(?\d{2,4}\)?[\s\-]?\d{3}[\s\-]?\d{3,4}\b"
PASSPORT_REGEX = r"\bpassport\s*(no)?[\s:-]*[A-Za-z0-9]+\b"
DATE_REGEX = r"\b\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}\b"

PII_PATTERNS = {
    "EMAIL": EMAIL_REGEX,
    "PHONE": PHONE_REGEX,
    "PASSPORT": PASSPORT_REGEX,
    "DATE": DATE_REGEX,
}

AVIATION_KEYWORDS = [
    "cabin crew",
    "flight attendant",
    "airline",
    "aviation",
    "safety training",
    "easa",
    "iata",
    "inflight",
    "airport",
    "crew member",
    "check in",
]

_WS_RE = re.compile(r"\s+")

# ============================================================
#                TEXT NORMALIZATION
# ============================================================
def normalize_text(text: str) -> str:
    """
    Standardize text: remove unicode noise, unify whitespace, strip.
    Used by both preprocessing and API scoring.
    """
    if not text:
        return ""
    text = text.replace("\u00a0", " ")
    text = text.replace("\r", " ")
    text = _WS_RE.sub(" ", text).strip()
    return text

def normalize_label(label: str) -> str:
    """
    Normalize NER labels: uppercase, trimmed.
    """
    if not isinstance(label, str):
        return None
    return label.strip().upper()

# ============================================================
#                ANONYMIZATION
# ============================================================
def anonymize_text(text: str) -> str:
    """
    Replace PII with placeholders <EMAIL>, <PHONE>, etc.
    """
    for placeholder, pattern in PII_PATTERNS.items():
        text = re.sub(pattern, f"<{placeholder}>", text, flags=re.IGNORECASE)

    text = re.sub(
        r"(name\s*[:\-]\s*)([A-Za-z ]+)",
        r"\1<NAME>",
        text,
        flags=re.IGNORECASE
    )

    return text

def get_aviation_trigger(text: str):
    """Return the keyword that triggers aviation classification."""
    lowered = text.lower()
    for kw in AVIATION_KEYWORDS:
        pattern = r"\b" + re.escape(kw) + r"\b"
        if re.search(pattern, lowered):
            return kw
    return None

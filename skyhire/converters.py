import os
import json
from collections import defaultdict
from .utils import normalize_label

# ============================================================
#                      CONSTANT PATHS (Default)
# ============================================================
RAW_CV_DIR = "./data/raw_cvs/"
CLEANED_CV_DIR = "./data/cleaned_cvs/"
OUTPUT_NER_FILE = "./data/cv_ner_format/cv_dataset.jsonl"
LOG_FILE = "./data/logs/ner_conversion_log.txt"

# ============================================================
#                   AVIATION-SPECIFIC LABELS
# ============================================================
GENERAL_SKILL_LABELS = {
    "SKILL",
    "SKILL: BUILDING",
    "SKILL: KNOWLEDGE",
    "SKILL: SUPERVISION",
    "SKILL: PLANNING",
    "SKILL: MATERIALS",
    "SKILL: EQUIPMENT",
    "SKILL: RESPONSIBILITIES",
}

AVIATION_LABELS = {
    "AVIATION: ROLE",
    "AVIATION: TRAINING",
    "AVIATION: CERTIFICATION",
    "AVIATION: AIRCRAFT",
    "AVIATION: EXPERIENCE",
    "AVIATION: SAFETY",
    "AVIATION: LANGUAGE",
}

VALID_LABELS = set(GENERAL_SKILL_LABELS) | AVIATION_LABELS

INVALID_LABELS = {
    "SKILL: PASSPORT",
    "SKILL: NATIONALITY",
    "SKILL: RELIGION",
    "SKILL: MARITAL STATUS",
    "SKILL: PERSONAL",
    "SKILL: EMAIL",
    "SKILL: PERMANENT",
    "SKILL: SKYPE",
}

def validate_span(start, end, text):
    if start < 0 or end > len(text) or start >= end:
        return False
    return True

def filter_annotations(raw_annotations, stats):
    filtered = []

    for start, end, label in raw_annotations:
        norm_label = normalize_label(label)

        stats["total_annotations"] += 1

        if norm_label in INVALID_LABELS:
            stats["dropped_invalid"].append(norm_label)
            continue

        if norm_label not in VALID_LABELS:
            stats["dropped_unknown"].append(norm_label)
            continue

        filtered.append((start, end, norm_label))
        stats["kept"].append(norm_label)

    return filtered

def build_ner_entry(cleaned_text, raw_annotations, stats):
    entities = []

    for start, end, label in filter_annotations(raw_annotations, stats):
        if not validate_span(start, end, cleaned_text):
            stats["invalid_spans"].append(label)
            continue

        entities.append([start, end, label])

    return {"text": cleaned_text, "entities": entities}

def convert_all_to_ner():
    os.makedirs(os.path.dirname(OUTPUT_NER_FILE), exist_ok=True)
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    log_lines = []
    ner_lines = []

    global_stats = defaultdict(int)
    label_stats = defaultdict(int)

    if not os.path.exists(RAW_CV_DIR):
        print(f"Warning: Raw CV directory '{RAW_CV_DIR}' not found.")
        return

    for filename in os.listdir(RAW_CV_DIR):
        if not filename.endswith(".json"):
            continue

        per_file_stats = {
            "total_annotations": 0,
            "dropped_invalid": [],
            "dropped_unknown": [],
            "invalid_spans": [],
            "kept": []
        }

        try:
            # Load Raw and Cleaned
            raw_path = os.path.join(RAW_CV_DIR, filename)
            clean_path = os.path.join(CLEANED_CV_DIR, filename)

            if not os.path.exists(clean_path):
                 log_lines.append(f"[SKIP] {filename}: Cleaned version not found")
                 continue

            with open(raw_path, "r", encoding="utf-8") as f:
                raw_cv = json.load(f)
            with open(clean_path, "r", encoding="utf-8") as f:
                cleaned_cv = json.load(f)

            # CRITICAL FIX: Use RAW text because annotations are based on raw offsets.
            # Using cleaned text shifts indices and breaks entities.
            target_text = raw_cv.get("text", "")
            raw_annotations = raw_cv.get("annotations", [])

            entry = build_ner_entry(target_text, raw_annotations, per_file_stats)
            ner_lines.append(json.dumps(entry))

            for k in per_file_stats["kept"]:
                label_stats[k] += 1
            global_stats["processed_files"] += 1
            global_stats["total_entities"] += len(entry["entities"])

            log_lines.append(
                f"[OK] {filename} | Entities: {len(entry['entities'])} | "
                f"Dropped invalid: {len(per_file_stats['dropped_invalid'])}, "
                f"Dropped unknown: {len(per_file_stats['dropped_unknown'])}"
            )

        except Exception as e:
            log_lines.append(f"[ERROR] {filename}: {str(e)}")
            global_stats["errors"] += 1

    with open(OUTPUT_NER_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(ner_lines))

    with open(LOG_FILE, "w", encoding="utf-8") as log:
        log.write("\n".join(log_lines))
        log.write("\n\n===== DATASET STATISTICS =====\n")
        for k, v in global_stats.items():
            log.write(f"{k}: {v}\n")

        log.write("\n===== LABEL COUNTS =====\n")
        for label, count in label_stats.items():
            log.write(f"{label}: {count}\n")

    print("✅ NER conversion completed. JSONL file created.")
    print(f"✅ Total files: {global_stats['processed_files']}")
    print(f"✅ Total entities: {global_stats['total_entities']}")

if __name__ == "__main__":
    convert_all_to_ner()

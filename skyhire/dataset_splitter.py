import os
import json
import random
from .converters import OUTPUT_NER_FILE

TRAIN_FILE = "./data/cv_ner_format/train.jsonl"
DEV_FILE = "./data/cv_ner_format/dev.jsonl"
TEST_FILE = "./data/cv_ner_format/test.jsonl"

def split_dataset(train_ratio=0.8, dev_ratio=0.1):
    if not os.path.exists(OUTPUT_NER_FILE):
        print(f"Error: {OUTPUT_NER_FILE} not found.")
        return

    print(f"✂️ Splitting dataset {OUTPUT_NER_FILE}...")
    
    with open(OUTPUT_NER_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    random.seed(42)
    random.shuffle(lines)

    total = len(lines)
    train_end = int(total * train_ratio)
    dev_end = train_end + int(total * dev_ratio)

    train_data = lines[:train_end]
    dev_data = lines[train_end:dev_end]
    test_data = lines[dev_end:]

    def save_jsonl(path, data):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(data)
        print(f"✅ Saved {len(data)} entries to {path}")

    save_jsonl(TRAIN_FILE, train_data)
    save_jsonl(DEV_FILE, dev_data)
    save_jsonl(TEST_FILE, test_data)

if __name__ == "__main__":
    split_dataset()

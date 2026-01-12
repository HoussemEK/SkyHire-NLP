import os
import json
import pandas as pd
from .converters import CLEANED_CV_DIR

OUTPUT_METADATA_FILE = "./data/cv_metadata.csv"

def build_metadata():
    print(f"📂 Building metadata from {CLEANED_CV_DIR}...")
    
    if not os.path.exists(CLEANED_CV_DIR):
        print(f"Error: {CLEANED_CV_DIR} not found.")
        return

    metadata = []
    
    for filename in os.listdir(CLEANED_CV_DIR):
        if not filename.endswith(".json"):
            continue
            
        file_path = os.path.join(CLEANED_CV_DIR, filename)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            text = data.get("text", "")
            entities = data.get("entities", []) # if present in cleaned
            
            metadata.append({
                "filename": filename,
                "text_length": len(text),
                "entity_count": len(entities),
                "language": "english" # default or inferred
            })
        except Exception as e:
            print(f"Error processing {filename}: {e}")

    if metadata:
        df = pd.DataFrame(metadata)
        df.to_csv(OUTPUT_METADATA_FILE, index=False)
        print(f"✅ Metadata saved to {OUTPUT_METADATA_FILE} ({len(df)} entries)")
    else:
        print("⚠️ No metadata entries created.")

if __name__ == "__main__":
    build_metadata()

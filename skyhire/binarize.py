import spacy
from spacy.tokens import DocBin
import json
import sys
import os

def convert_jsonl_to_spacy(input_path, output_path):
    print(f"Converting {input_path} -> {output_path}")
    nlp = spacy.blank("en")
    db = DocBin()
    
    skipped = 0
    total = 0
    
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line: 
                continue
            
            total += 1
            data = json.loads(line)
            text = data["text"]
            ents = data["entities"]
            
            doc = nlp.make_doc(text)
            spans = []
            for start, end, label in ents:
                span = doc.char_span(start, end, label=label, alignment_mode="contract")
                if span is None:
                    # print(f"Skipping invalid span: {start}, {end}, {label}")
                    continue
                spans.append(span)
            
            # Filter overlapping spans (spaCy doesn't allow them)
            filtered_spans = spacy.util.filter_spans(spans)
            doc.ents = filtered_spans
            db.add(doc)

    db.to_disk(output_path)
    print(f"Saved {output_path}. Total docs: {total}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python -m skyhire.binarize <input_jsonl> <output_spacy>")
        sys.exit(1)
    
    convert_jsonl_to_spacy(sys.argv[1], sys.argv[2])

import spacy
from spacy.tokens import DocBin
import sys

def inspect_data(path):
    print(f"--- Inspecting {path} ---")
    nlp = spacy.blank("en")
    db = DocBin().from_disk(path)
    docs = list(db.get_docs(nlp.vocab))
    
    print(f"Total Docs: {len(docs)}")
    
    for i, doc in enumerate(docs[:5]):
        print(f"\nDoc {i}: '{doc.text[:50]}...'")
        if doc.ents:
            print(f"  Entities: {[(ent.text, ent.label_) for ent in doc.ents]}")
        else:
            print("  NO ENTITIES FOUND")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        inspect_data(sys.argv[1])
    else:
        inspect_data("data/cv_ner_format/train.spacy")

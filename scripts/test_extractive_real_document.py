import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing.pipeline import preprocess_document

file_path = "data/Plycopie.pdf"

result = preprocess_document(file_path)

print("\n========== TEST DU DOCUMENT RÉEL ==========")
print("Nombre de caractères :", len(result["text"]))
print("Nombre de phrases :", result["num_sentences"])

print("\n========== 15 PREMIÈRES UNITÉS ==========")

for i, sentence in enumerate(result["sentences"][:15], start=1):
    print(f"{i}. {sentence}")
    print("Nombre de mots :", len(sentence.split()))
    print("-" * 50)

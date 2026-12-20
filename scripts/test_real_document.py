
import sys
from pathlib import Path

# Ajouter la racine du projet au chemin Python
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

print("\n========== APERÇU DU TEXTE ==========")
print(result["text"][:1000])

print("\n========== PREMIÈRES PHRASES ==========")
for i, sentence in enumerate(result["sentences"][:5], start=1):
    print(f"{i}. {sentence}")
print("\n========== 20 PREMIÈRES PHRASES ==========")

for i, sentence in enumerate(result["sentences"][:20], start=1):
    print(f"{i}. {sentence}")

    
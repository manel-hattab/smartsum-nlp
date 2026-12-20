
import sys
import time
import os
from pathlib import Path

# FIX Windows: Désactiver parallélisme tokenizers
os.environ["TOKENIZERS_PARALLELISM"] = "false"

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# FIX CRITIQUE: Importer transformers AVANT datasets
# Conflit DLL sur Windows - import order matters
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from datasets import load_dataset
from rouge_score import rouge_scorer
from tqdm import tqdm

from src.summarization.abstractive import abstractive_summarize

# Configuration
DATASET_NAME = "csebuetnlp/xlsum"
LANGUAGE = "french"
NUM_EXAMPLES = 1086  # Full test set

# Ajout d'un argument optionnel pour test rapide
if "--smoke-test" in sys.argv:
    NUM_EXAMPLES = 5
    print("MODE: Smoke test (5 exemples)")
else:
    print("MODE: Évaluation complète (1086 exemples)")

print("=" * 70)
print("ÉVALUATION ABSTRACTIVE - mT5 SUR XL-SUM")
print("=" * 70)

# 1. Chargement du modèle d'abord
print("\nChargement du modèle mT5...", flush=True)

load_start = time.perf_counter()

tokenizer = AutoTokenizer.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
model = AutoModelForSeq2SeqLM.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")

model.to("cpu")
model.eval()

load_time = time.perf_counter() - load_start

print(f"Modèle chargé en {load_time:.2f} secondes", flush=True)

# 2. Chargement du dataset
print("\nChargement du dataset XL-Sum...", flush=True)

dataset = load_dataset(
    DATASET_NAME,
    LANGUAGE,
    split="test",
    trust_remote_code=True
)

print(f"Dataset chargé. Taille : {len(dataset)} exemples", flush=True)

test_data = dataset.select(range(NUM_EXAMPLES))

print(f"Nombre d'articles sélectionnés : {len(test_data)}", flush=True)

# Libérer la mémoire du dataset complet
del dataset

print("Dataset complet libéré de la mémoire.", flush=True)

# 3. Initialisation de ROUGE
scorer = rouge_scorer.RougeScorer(
    ["rouge1", "rouge2", "rougeL"],
    use_stemmer=False
)

scores = {
    "rouge1": [],
    "rouge2": [],
    "rougeL": []
}

generation_times = []
generated_summaries = []

# 4. Génération et évaluation
print("\nGénération des résumés...")

for example in tqdm(test_data):
    article = example["text"]
    reference = example["summary"]

    start = time.perf_counter()

    # Passer le modèle directement pour éviter double chargement
    generated_summary = abstractive_summarize(
        article,
        tokenizer=tokenizer,
        model=model
    )

    elapsed = time.perf_counter() - start

    generation_times.append(elapsed)
    generated_summaries.append(generated_summary)

    result = scorer.score(reference, generated_summary)

    for metric in scores:
        scores[metric].append(result[metric].fmeasure)

# 5. Calcul des moyennes ROUGE
print("\n" + "=" * 70)
print("RÉSULTATS DE L'ÉVALUATION")
print("=" * 70)

for metric, values in scores.items():
    average = sum(values) / len(values)
    print(f"{metric.upper()} : {average:.4f}")

average_time = sum(generation_times) / len(generation_times)
total_time = sum(generation_times)

print(f"\nTemps moyen par article : {average_time:.2f} secondes")
print(f"Temps total de génération : {total_time:.2f} secondes")
print(f"Temps de chargement du modèle : {load_time:.2f} secondes")

# 6. Affichage du premier exemple
print("\n" + "=" * 70)
print("EXEMPLE DE RÉSUMÉ")
print("=" * 70)

print("\nTitre :")
print(test_data[0]["title"])

print("\nRésumé de référence :")
print(test_data[0]["summary"])

print("\nRésumé généré par mT5 :")
print(generated_summaries[0])

# 7. Fin
print("\n" + "=" * 70)
print("ÉVALUATION TERMINÉE")
print("=" * 70)

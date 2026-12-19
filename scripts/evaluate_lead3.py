
import sys
from pathlib import Path

# Ajouter la racine du projet au chemin Python
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
import argparse
from datasets import load_dataset
from tqdm import tqdm

from src.summarization.extractive import lead3_summarize
from src.evaluation.rouge_evaluator import calculate_rouge


def evaluate_lead3(limit=None):

    print("Chargement du test set XL-Sum français...")

    dataset = load_dataset(
        "csebuetnlp/xlsum",
        "french",
        split="test"
    )

    if limit is not None:
        dataset = dataset.select(range(min(limit, len(dataset))))

    print("Nombre d'articles :", len(dataset))

    results = {
        "rouge1": [],
        "rouge2": [],
        "rougeL": []
    }

    for article in tqdm(dataset, desc="Évaluation Lead-3"):

        text = article["text"]
        reference = article["summary"]

        prediction = lead3_summarize(text)

        scores = calculate_rouge(prediction, reference)

        for metric in results:
            results[metric].append(scores[metric])

    print("\n========== RÉSULTATS LEAD-3 ==========")

    for metric, values in results.items():
        average = sum(values) / len(values)
        print(f"{metric.upper()}: {average:.4f}")

    print("\nÉvaluation terminée.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Nombre d'articles à évaluer. Omettre pour le test complet."
    )

    args = parser.parse_args()

    evaluate_lead3(limit=args.limit)

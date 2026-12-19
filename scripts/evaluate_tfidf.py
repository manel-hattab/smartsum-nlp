import sys
from pathlib import Path

# Ajouter la racine du projet au chemin Python
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
import argparse
from datasets import load_dataset
from tqdm import tqdm

from src.summarization.extractive import tfidf_summarize
from src.evaluation.rouge_evaluator import calculate_rouge


def evaluate_tfidf(limit=None, num_sentences=3):

    print(f"Chargement du test set XL-Sum français...")

    dataset = load_dataset(
        "csebuetnlp/xlsum",
        "french",
        split="test"
    )

    if limit is not None:
        dataset = dataset.select(range(min(limit, len(dataset))))

    print(f"Nombre d'articles : {len(dataset)}")
    print(f"Nombre de phrases par résumé : {num_sentences}")

    results = {
        "rouge1": [],
        "rouge2": [],
        "rougeL": []
    }

    for article in tqdm(dataset, desc="Évaluation TF-IDF"):

        text = article["text"]
        reference = article["summary"]

        prediction = tfidf_summarize(text, num_sentences=num_sentences)

        scores = calculate_rouge(prediction, reference)

        for metric in results:
            results[metric].append(scores[metric])

    print("\n========== RÉSULTATS TF-IDF ==========")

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
        help="Nombre d'articles à évaluer (par défaut : 5)."
    )
    parser.add_argument(
        "--num-sentences",
        type=int,
        default=3,
        help="Nombre de phrases à inclure dans le résumé (par défaut : 3)."
    )

    args = parser.parse_args()

    evaluate_tfidf(limit=args.limit, num_sentences=args.num_sentences)

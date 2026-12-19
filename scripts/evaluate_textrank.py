import sys
from pathlib import Path

# Ajouter la racine du projet au chemin Python
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
import argparse
from datasets import load_dataset
from tqdm import tqdm

from src.summarization.extractive import textrank_summarize
from src.evaluation.rouge_evaluator import calculate_rouge


def evaluate_textrank(limit=None, num_sentences=3, similarity_threshold=0.1):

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
    print(f"Seuil de similarité : {similarity_threshold}")

    results = {
        "rouge1": [],
        "rouge2": [],
        "rougeL": []
    }

    for article in tqdm(dataset, desc="Évaluation TextRank"):

        text = article["text"]
        reference = article["summary"]

        prediction = textrank_summarize(
            text, 
            num_sentences=num_sentences,
            similarity_threshold=similarity_threshold
        )

        scores = calculate_rouge(prediction, reference)

        for metric in results:
            results[metric].append(scores[metric])

    print("\n========== RÉSULTATS TEXTRANK ==========")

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
    parser.add_argument(
        "--similarity-threshold",
        type=float,
        default=0.1,
        help="Seuil de similarité pour créer une arête (par défaut : 0.1)."
    )

    args = parser.parse_args()

    evaluate_textrank(
        limit=args.limit, 
        num_sentences=args.num_sentences,
        similarity_threshold=args.similarity_threshold
    )

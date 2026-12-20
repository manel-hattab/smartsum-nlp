#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Évaluation comparative des 4 méthodes sur 50 exemples XL-Sum français.

Évalue Lead-3, TF-IDF, TextRank et mT5 sur exactement les mêmes 50 articles
sélectionnés de manière reproductible (seed fixe) depuis le test set XL-Sum.

Cette évaluation réduite permet de comparer les méthodes de manière équitable
tout en restant gérable sur CPU.
"""

import sys
import time
import os
import json
import csv
import random
from pathlib import Path
from datetime import datetime

# FIX Windows: Désactiver parallélisme tokenizers
os.environ["TOKENIZERS_PARALLELISM"] = "false"

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# FIX CRITIQUE: Importer transformers AVANT datasets (Windows DLL conflict)
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from datasets import load_dataset
from tqdm import tqdm

from src.summarization.extractive import (
    lead3_summarize,
    tfidf_summarize,
    textrank_summarize
)
from src.summarization.abstractive import abstractive_summarize
from src.evaluation.rouge_evaluator import calculate_rouge

# Configuration
DATASET_NAME = "csebuetnlp/xlsum"
LANGUAGE = "french"
NUM_EXAMPLES = 50
RANDOM_SEED = 42  # Pour reproductibilité

RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Paramètres des méthodes
NUM_SENTENCES = 3
SIMILARITY_THRESHOLD = 0.1  # TextRank

print("=" * 80)
print("ÉVALUATION COMPARATIVE - 4 MÉTHODES SUR 50 EXEMPLES XL-SUM FRANÇAIS")
print("=" * 80)
print(f"\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"Dataset: {DATASET_NAME} ({LANGUAGE})")
print(f"Nombre d'exemples: {NUM_EXAMPLES}")
print(f"Seed aléatoire: {RANDOM_SEED}")
print(f"Répertoire de sortie: {RESULTS_DIR}")
print()

# 1. Chargement et sélection du dataset
print("=" * 80)
print("ÉTAPE 1: CHARGEMENT ET SÉLECTION DU DATASET")
print("=" * 80)

dataset = load_dataset(
    DATASET_NAME,
    LANGUAGE,
    split="test",
    trust_remote_code=True
)

print(f"✓ Dataset complet chargé: {len(dataset)} articles")

# Sélection reproductible de 50 exemples
random.seed(RANDOM_SEED)
selected_indices = sorted(random.sample(range(len(dataset)), NUM_EXAMPLES))

print(f"✓ Sélection de {NUM_EXAMPLES} exemples (seed={RANDOM_SEED})")
print(f"  Indices: {selected_indices[:5]}...{selected_indices[-5:]}")

test_sample = dataset.select(selected_indices)

print(f"✓ Échantillon créé: {len(test_sample)} articles")
print()

# 2. Chargement du modèle mT5
print("=" * 80)
print("ÉTAPE 2: CHARGEMENT DU MODÈLE mT5")
print("=" * 80)

print("Chargement du modèle mT5...", flush=True)
model_load_start = time.time()

tokenizer = AutoTokenizer.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
model = AutoModelForSeq2SeqLM.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
model.to("cpu")
model.eval()

model_load_time = time.time() - model_load_start
print(f"✓ Modèle chargé en {model_load_time:.2f}s", flush=True)
print()

# Structure pour stocker tous les résultats
all_results = []

# 3. Évaluation de chaque article avec les 4 méthodes
print("=" * 80)
print("ÉTAPE 3: ÉVALUATION DES 4 MÉTHODES")
print("=" * 80)
print()

for idx, article in enumerate(tqdm(test_sample, desc="Évaluation")):
    article_result = {
        "sample_idx": idx,
        "dataset_idx": selected_indices[idx],
        "reference": article["summary"],
        "text_length": len(article["text"]),
        "methods": {}
    }
    
    # Lead-3
    start = time.perf_counter()
    try:
        pred_lead3 = lead3_summarize(article["text"])
        scores_lead3 = calculate_rouge(pred_lead3, article["summary"])
        article_result["methods"]["lead3"] = {
            "prediction": pred_lead3,
            "rouge1": scores_lead3["rouge1"],
            "rouge2": scores_lead3["rouge2"],
            "rougeL": scores_lead3["rougeL"],
            "time": time.perf_counter() - start,
            "error": None
        }
    except Exception as e:
        article_result["methods"]["lead3"] = {
            "prediction": "",
            "rouge1": 0.0,
            "rouge2": 0.0,
            "rougeL": 0.0,
            "time": time.perf_counter() - start,
            "error": str(e)
        }
    
    # TF-IDF
    start = time.perf_counter()
    try:
        pred_tfidf = tfidf_summarize(article["text"], num_sentences=NUM_SENTENCES)
        scores_tfidf = calculate_rouge(pred_tfidf, article["summary"])
        article_result["methods"]["tfidf"] = {
            "prediction": pred_tfidf,
            "rouge1": scores_tfidf["rouge1"],
            "rouge2": scores_tfidf["rouge2"],
            "rougeL": scores_tfidf["rougeL"],
            "time": time.perf_counter() - start,
            "error": None
        }
    except Exception as e:
        article_result["methods"]["tfidf"] = {
            "prediction": "",
            "rouge1": 0.0,
            "rouge2": 0.0,
            "rougeL": 0.0,
            "time": time.perf_counter() - start,
            "error": str(e)
        }
    
    # TextRank
    start = time.perf_counter()
    try:
        pred_textrank = textrank_summarize(
            article["text"],
            num_sentences=NUM_SENTENCES,
            similarity_threshold=SIMILARITY_THRESHOLD
        )
        scores_textrank = calculate_rouge(pred_textrank, article["summary"])
        article_result["methods"]["textrank"] = {
            "prediction": pred_textrank,
            "rouge1": scores_textrank["rouge1"],
            "rouge2": scores_textrank["rouge2"],
            "rougeL": scores_textrank["rougeL"],
            "time": time.perf_counter() - start,
            "error": None
        }
    except Exception as e:
        article_result["methods"]["textrank"] = {
            "prediction": "",
            "rouge1": 0.0,
            "rouge2": 0.0,
            "rougeL": 0.0,
            "time": time.perf_counter() - start,
            "error": str(e)
        }
    
    # mT5
    start = time.perf_counter()
    try:
        pred_mt5 = abstractive_summarize(
            article["text"],
            tokenizer=tokenizer,
            model=model
        )
        scores_mt5 = calculate_rouge(pred_mt5, article["summary"])
        article_result["methods"]["mt5"] = {
            "prediction": pred_mt5,
            "rouge1": scores_mt5["rouge1"],
            "rouge2": scores_mt5["rouge2"],
            "rougeL": scores_mt5["rougeL"],
            "time": time.perf_counter() - start,
            "error": None
        }
    except Exception as e:
        article_result["methods"]["mt5"] = {
            "prediction": "",
            "rouge1": 0.0,
            "rouge2": 0.0,
            "rougeL": 0.0,
            "time": time.perf_counter() - start,
            "error": str(e)
        }
    
    all_results.append(article_result)

print(f"\n✓ Évaluation terminée sur {len(all_results)} articles")
print()

# 4. Calcul des métriques agrégées
print("=" * 80)
print("ÉTAPE 4: CALCUL DES MÉTRIQUES AGRÉGÉES")
print("=" * 80)
print()

aggregate_metrics = {}

for method in ["lead3", "tfidf", "textrank", "mt5"]:
    rouge1_scores = []
    rouge2_scores = []
    rougeL_scores = []
    times = []
    failures = 0
    
    for result in all_results:
        method_data = result["methods"][method]
        if method_data["error"] is None:
            rouge1_scores.append(method_data["rouge1"])
            rouge2_scores.append(method_data["rouge2"])
            rougeL_scores.append(method_data["rougeL"])
        else:
            failures += 1
        times.append(method_data["time"])
    
    aggregate_metrics[method] = {
        "rouge1": sum(rouge1_scores) / len(rouge1_scores) if rouge1_scores else 0.0,
        "rouge2": sum(rouge2_scores) / len(rouge2_scores) if rouge2_scores else 0.0,
        "rougeL": sum(rougeL_scores) / len(rougeL_scores) if rougeL_scores else 0.0,
        "avg_time": sum(times) / len(times),
        "total_time": sum(times),
        "failures": failures,
        "successful": len(rouge1_scores)
    }

# 5. Sauvegarde des résultats
print("=" * 80)
print("ÉTAPE 5: SAUVEGARDE DES RÉSULTATS")
print("=" * 80)
print()

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# 5.1 Résultats détaillés en JSON
detailed_file = RESULTS_DIR / f"comparison_50_detailed_{timestamp}.json"
with open(detailed_file, "w", encoding="utf-8") as f:
    output = {
        "metadata": {
            "evaluation_date": datetime.now().isoformat(),
            "dataset": f"{DATASET_NAME} ({LANGUAGE})",
            "num_examples": NUM_EXAMPLES,
            "random_seed": RANDOM_SEED,
            "selected_indices": selected_indices,
            "model_load_time": model_load_time
        },
        "parameters": {
            "extractive_num_sentences": NUM_SENTENCES,
            "textrank_similarity_threshold": SIMILARITY_THRESHOLD,
            "mt5_max_input_length": 512,
            "mt5_max_output_length": 84,
            "mt5_num_beams": 4
        },
        "per_article_results": all_results,
        "aggregate_metrics": aggregate_metrics
    }
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"✓ Résultats détaillés: {detailed_file.name}")

# 5.2 Métriques agrégées en JSON
metrics_file = RESULTS_DIR / f"comparison_50_metrics_{timestamp}.json"
with open(metrics_file, "w", encoding="utf-8") as f:
    json.dump({
        "metadata": {
            "evaluation_date": datetime.now().isoformat(),
            "num_examples": NUM_EXAMPLES,
            "random_seed": RANDOM_SEED
        },
        "metrics": aggregate_metrics
    }, f, ensure_ascii=False, indent=2)

print(f"✓ Métriques agrégées: {metrics_file.name}")

# 5.3 Résultats par article en CSV
csv_file = RESULTS_DIR / f"comparison_50_per_article_{timestamp}.csv"
with open(csv_file, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "sample_idx", "dataset_idx", "text_length",
        "lead3_rouge1", "lead3_rouge2", "lead3_rougeL", "lead3_time",
        "tfidf_rouge1", "tfidf_rouge2", "tfidf_rougeL", "tfidf_time",
        "textrank_rouge1", "textrank_rouge2", "textrank_rougeL", "textrank_time",
        "mt5_rouge1", "mt5_rouge2", "mt5_rougeL", "mt5_time"
    ])
    
    for result in all_results:
        writer.writerow([
            result["sample_idx"],
            result["dataset_idx"],
            result["text_length"],
            result["methods"]["lead3"]["rouge1"],
            result["methods"]["lead3"]["rouge2"],
            result["methods"]["lead3"]["rougeL"],
            result["methods"]["lead3"]["time"],
            result["methods"]["tfidf"]["rouge1"],
            result["methods"]["tfidf"]["rouge2"],
            result["methods"]["tfidf"]["rougeL"],
            result["methods"]["tfidf"]["time"],
            result["methods"]["textrank"]["rouge1"],
            result["methods"]["textrank"]["rouge2"],
            result["methods"]["textrank"]["rougeL"],
            result["methods"]["textrank"]["time"],
            result["methods"]["mt5"]["rouge1"],
            result["methods"]["mt5"]["rouge2"],
            result["methods"]["mt5"]["rougeL"],
            result["methods"]["mt5"]["time"]
        ])

print(f"✓ Résultats CSV: {csv_file.name}")
print()

# 6. Affichage du tableau de comparaison
print("=" * 80)
print("RÉSULTATS FINAUX - COMPARAISON DES 4 MÉTHODES (50 EXEMPLES)")
print("=" * 80)
print()
print(f"{'Méthode':<15} {'ROUGE-1':<10} {'ROUGE-2':<10} {'ROUGE-L':<10} {'Temps (s)':<12} {'Échecs':<8}")
print("-" * 80)

for method, label in [
    ("lead3", "Lead-3"),
    ("tfidf", "TF-IDF"),
    ("textrank", "TextRank"),
    ("mt5", "mT5")
]:
    m = aggregate_metrics[method]
    print(f"{label:<15} {m['rouge1']:<10.4f} {m['rouge2']:<10.4f} {m['rougeL']:<10.4f} {m['total_time']:<12.2f} {m['failures']:<8}")

print()
print("=" * 80)
print("NOTES IMPORTANTES")
print("=" * 80)
print(f"• Évaluation sur {NUM_EXAMPLES} exemples (seed={RANDOM_SEED})")
print("• mT5 tronque l'entrée aux 512 premiers tokens")
print("• Les résultats représentent des articles BBC en français")
print("• Cette évaluation permet une comparaison équitable des 4 méthodes")
print()
print(f"Fichiers sauvegardés dans: {RESULTS_DIR}")
print(f"  - {detailed_file.name}")
print(f"  - {metrics_file.name}")
print(f"  - {csv_file.name}")
print()
print("=" * 80)
print("ÉVALUATION TERMINÉE")
print("=" * 80)

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Évaluation complète des 4 méthodes de résumé sur XL-Sum français.

Évalue sur les 1,086 articles du test set:
- Lead-3 (baseline extractif)
- TF-IDF (extractif)
- TextRank (extractif)
- mT5 (abstractif)

Utilise la même implémentation ROUGE et les mêmes données pour tous.
Sauvegarde les résultats par article et les métriques agrégées.
"""

import sys
import time
import os
import json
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
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Paramètres des méthodes extractives
NUM_SENTENCES = 3
SIMILARITY_THRESHOLD = 0.1  # Pour TextRank

print("=" * 80)
print("ÉVALUATION COMPLÈTE - 4 MÉTHODES SUR XL-SUM FRANÇAIS (1086 ARTICLES)")
print("=" * 80)
print(f"\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"Dataset: {DATASET_NAME} ({LANGUAGE})")
print(f"Répertoire de sortie: {RESULTS_DIR}")
print()

# 1. Chargement du dataset
print("=" * 80)
print("ÉTAPE 1: CHARGEMENT DU DATASET")
print("=" * 80)

dataset = load_dataset(
    DATASET_NAME,
    LANGUAGE,
    split="test",
    trust_remote_code=True
)

print(f"✓ Dataset chargé: {len(dataset)} articles")
print()

# 2. Évaluation Lead-3
print("=" * 80)
print("ÉTAPE 2: ÉVALUATION LEAD-3")
print("=" * 80)

lead3_results = {
    "method": "Lead-3",
    "num_articles": len(dataset),
    "parameters": {"num_sentences": NUM_SENTENCES},
    "per_article": [],
    "failed": [],
    "metrics": {"rouge1": [], "rouge2": [], "rougeL": []},
    "timing": {"start": time.time(), "per_article": []}
}

for idx, article in enumerate(tqdm(dataset, desc="Lead-3")):
    start = time.perf_counter()
    
    try:
        prediction = lead3_summarize(article["text"])
        scores = calculate_rouge(prediction, article["summary"])
        
        lead3_results["per_article"].append({
            "idx": idx,
            "prediction": prediction,
            "reference": article["summary"],
            "rouge1": scores["rouge1"],
            "rouge2": scores["rouge2"],
            "rougeL": scores["rougeL"]
        })
        
        for metric in ["rouge1", "rouge2", "rougeL"]:
            lead3_results["metrics"][metric].append(scores[metric])
            
    except Exception as e:
        lead3_results["failed"].append({"idx": idx, "error": str(e)})
    
    lead3_results["timing"]["per_article"].append(time.perf_counter() - start)

lead3_results["timing"]["total"] = time.time() - lead3_results["timing"]["start"]

# Calcul des moyennes
lead3_results["aggregate"] = {
    "rouge1": sum(lead3_results["metrics"]["rouge1"]) / len(lead3_results["metrics"]["rouge1"]),
    "rouge2": sum(lead3_results["metrics"]["rouge2"]) / len(lead3_results["metrics"]["rouge2"]),
    "rougeL": sum(lead3_results["metrics"]["rougeL"]) / len(lead3_results["metrics"]["rougeL"]),
    "avg_time_per_article": sum(lead3_results["timing"]["per_article"]) / len(lead3_results["timing"]["per_article"]),
    "total_time": lead3_results["timing"]["total"]
}

print(f"\n✓ Lead-3 terminé:")
print(f"  ROUGE-1: {lead3_results['aggregate']['rouge1']:.4f}")
print(f"  ROUGE-2: {lead3_results['aggregate']['rouge2']:.4f}")
print(f"  ROUGE-L: {lead3_results['aggregate']['rougeL']:.4f}")
print(f"  Échecs: {len(lead3_results['failed'])}")
print(f"  Temps total: {lead3_results['aggregate']['total_time']:.2f}s")
print()

# 3. Évaluation TF-IDF
print("=" * 80)
print("ÉTAPE 3: ÉVALUATION TF-IDF")
print("=" * 80)

tfidf_results = {
    "method": "TF-IDF",
    "num_articles": len(dataset),
    "parameters": {"num_sentences": NUM_SENTENCES},
    "per_article": [],
    "failed": [],
    "metrics": {"rouge1": [], "rouge2": [], "rougeL": []},
    "timing": {"start": time.time(), "per_article": []}
}

for idx, article in enumerate(tqdm(dataset, desc="TF-IDF")):
    start = time.perf_counter()
    
    try:
        prediction = tfidf_summarize(article["text"], num_sentences=NUM_SENTENCES)
        scores = calculate_rouge(prediction, article["summary"])
        
        tfidf_results["per_article"].append({
            "idx": idx,
            "prediction": prediction,
            "reference": article["summary"],
            "rouge1": scores["rouge1"],
            "rouge2": scores["rouge2"],
            "rougeL": scores["rougeL"]
        })
        
        for metric in ["rouge1", "rouge2", "rougeL"]:
            tfidf_results["metrics"][metric].append(scores[metric])
            
    except Exception as e:
        tfidf_results["failed"].append({"idx": idx, "error": str(e)})
    
    tfidf_results["timing"]["per_article"].append(time.perf_counter() - start)

tfidf_results["timing"]["total"] = time.time() - tfidf_results["timing"]["start"]

tfidf_results["aggregate"] = {
    "rouge1": sum(tfidf_results["metrics"]["rouge1"]) / len(tfidf_results["metrics"]["rouge1"]),
    "rouge2": sum(tfidf_results["metrics"]["rouge2"]) / len(tfidf_results["metrics"]["rouge2"]),
    "rougeL": sum(tfidf_results["metrics"]["rougeL"]) / len(tfidf_results["metrics"]["rougeL"]),
    "avg_time_per_article": sum(tfidf_results["timing"]["per_article"]) / len(tfidf_results["timing"]["per_article"]),
    "total_time": tfidf_results["timing"]["total"]
}

print(f"\n✓ TF-IDF terminé:")
print(f"  ROUGE-1: {tfidf_results['aggregate']['rouge1']:.4f}")
print(f"  ROUGE-2: {tfidf_results['aggregate']['rouge2']:.4f}")
print(f"  ROUGE-L: {tfidf_results['aggregate']['rougeL']:.4f}")
print(f"  Échecs: {len(tfidf_results['failed'])}")
print(f"  Temps total: {tfidf_results['aggregate']['total_time']:.2f}s")
print()

# 4. Évaluation TextRank
print("=" * 80)
print("ÉTAPE 4: ÉVALUATION TEXTRANK")
print("=" * 80)

textrank_results = {
    "method": "TextRank",
    "num_articles": len(dataset),
    "parameters": {
        "num_sentences": NUM_SENTENCES,
        "similarity_threshold": SIMILARITY_THRESHOLD
    },
    "per_article": [],
    "failed": [],
    "metrics": {"rouge1": [], "rouge2": [], "rougeL": []},
    "timing": {"start": time.time(), "per_article": []}
}

for idx, article in enumerate(tqdm(dataset, desc="TextRank")):
    start = time.perf_counter()
    
    try:
        prediction = textrank_summarize(
            article["text"],
            num_sentences=NUM_SENTENCES,
            similarity_threshold=SIMILARITY_THRESHOLD
        )
        scores = calculate_rouge(prediction, article["summary"])
        
        textrank_results["per_article"].append({
            "idx": idx,
            "prediction": prediction,
            "reference": article["summary"],
            "rouge1": scores["rouge1"],
            "rouge2": scores["rouge2"],
            "rougeL": scores["rougeL"]
        })
        
        for metric in ["rouge1", "rouge2", "rougeL"]:
            textrank_results["metrics"][metric].append(scores[metric])
            
    except Exception as e:
        textrank_results["failed"].append({"idx": idx, "error": str(e)})
    
    textrank_results["timing"]["per_article"].append(time.perf_counter() - start)

textrank_results["timing"]["total"] = time.time() - textrank_results["timing"]["start"]

textrank_results["aggregate"] = {
    "rouge1": sum(textrank_results["metrics"]["rouge1"]) / len(textrank_results["metrics"]["rouge1"]),
    "rouge2": sum(textrank_results["metrics"]["rouge2"]) / len(textrank_results["metrics"]["rouge2"]),
    "rougeL": sum(textrank_results["metrics"]["rougeL"]) / len(textrank_results["metrics"]["rougeL"]),
    "avg_time_per_article": sum(textrank_results["timing"]["per_article"]) / len(textrank_results["timing"]["per_article"]),
    "total_time": textrank_results["timing"]["total"]
}

print(f"\n✓ TextRank terminé:")
print(f"  ROUGE-1: {textrank_results['aggregate']['rouge1']:.4f}")
print(f"  ROUGE-2: {textrank_results['aggregate']['rouge2']:.4f}")
print(f"  ROUGE-L: {textrank_results['aggregate']['rougeL']:.4f}")
print(f"  Échecs: {len(textrank_results['failed'])}")
print(f"  Temps total: {textrank_results['aggregate']['total_time']:.2f}s")
print()

# 5. Évaluation mT5 (Abstractif)
print("=" * 80)
print("ÉTAPE 5: ÉVALUATION mT5 (ABSTRACTIF)")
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

mt5_results = {
    "method": "mT5 (Abstractive)",
    "num_articles": len(dataset),
    "parameters": {
        "max_input_length": 512,
        "max_output_length": 84,
        "num_beams": 4,
        "truncation": "first_512_tokens"
    },
    "per_article": [],
    "failed": [],
    "metrics": {"rouge1": [], "rouge2": [], "rougeL": []},
    "timing": {
        "model_load": model_load_time,
        "start": time.time(),
        "per_article": []
    }
}

for idx, article in enumerate(tqdm(dataset, desc="mT5")):
    start = time.perf_counter()
    
    try:
        prediction = abstractive_summarize(
            article["text"],
            tokenizer=tokenizer,
            model=model
        )
        scores = calculate_rouge(prediction, article["summary"])
        
        mt5_results["per_article"].append({
            "idx": idx,
            "prediction": prediction,
            "reference": article["summary"],
            "rouge1": scores["rouge1"],
            "rouge2": scores["rouge2"],
            "rougeL": scores["rougeL"]
        })
        
        for metric in ["rouge1", "rouge2", "rougeL"]:
            mt5_results["metrics"][metric].append(scores[metric])
            
    except Exception as e:
        mt5_results["failed"].append({"idx": idx, "error": str(e)})
    
    mt5_results["timing"]["per_article"].append(time.perf_counter() - start)

mt5_results["timing"]["total"] = time.time() - mt5_results["timing"]["start"]

mt5_results["aggregate"] = {
    "rouge1": sum(mt5_results["metrics"]["rouge1"]) / len(mt5_results["metrics"]["rouge1"]),
    "rouge2": sum(mt5_results["metrics"]["rouge2"]) / len(mt5_results["metrics"]["rouge2"]),
    "rougeL": sum(mt5_results["metrics"]["rougeL"]) / len(mt5_results["metrics"]["rougeL"]),
    "avg_time_per_article": sum(mt5_results["timing"]["per_article"]) / len(mt5_results["timing"]["per_article"]),
    "total_time": mt5_results["timing"]["total"],
    "model_load_time": model_load_time
}

print(f"\n✓ mT5 terminé:")
print(f"  ROUGE-1: {mt5_results['aggregate']['rouge1']:.4f}")
print(f"  ROUGE-2: {mt5_results['aggregate']['rouge2']:.4f}")
print(f"  ROUGE-L: {mt5_results['aggregate']['rougeL']:.4f}")
print(f"  Échecs: {len(mt5_results['failed'])}")
print(f"  Temps total: {mt5_results['aggregate']['total_time']:.2f}s")
print(f"  Temps moyen/article: {mt5_results['aggregate']['avg_time_per_article']:.2f}s")
print()

# 6. Sauvegarde des résultats
print("=" * 80)
print("ÉTAPE 6: SAUVEGARDE DES RÉSULTATS")
print("=" * 80)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Sauvegarder résultats détaillés par méthode
for results, name in [
    (lead3_results, "lead3"),
    (tfidf_results, "tfidf"),
    (textrank_results, "textrank"),
    (mt5_results, "mt5")
]:
    filename = RESULTS_DIR / f"{name}_full_evaluation_{timestamp}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"✓ {name}: {filename}")

# Créer un fichier de comparaison
comparison = {
    "evaluation_date": datetime.now().isoformat(),
    "dataset": f"{DATASET_NAME} ({LANGUAGE})",
    "num_articles": len(dataset),
    "methods": {
        "Lead-3": lead3_results["aggregate"],
        "TF-IDF": tfidf_results["aggregate"],
        "TextRank": textrank_results["aggregate"],
        "mT5": mt5_results["aggregate"]
    },
    "notes": {
        "rouge_implementation": "rouge-score (Google)",
        "stemmer": False,
        "mt5_input_truncation": "512 tokens (first tokens kept)",
        "extractive_num_sentences": NUM_SENTENCES,
        "textrank_similarity_threshold": SIMILARITY_THRESHOLD
    }
}

comparison_file = RESULTS_DIR / f"comparison_all_methods_{timestamp}.json"
with open(comparison_file, "w", encoding="utf-8") as f:
    json.dump(comparison, f, ensure_ascii=False, indent=2)
print(f"✓ Comparaison: {comparison_file}")
print()

# 7. Affichage du tableau final
print("=" * 80)
print("RÉSULTATS FINAUX - COMPARAISON DES 4 MÉTHODES")
print("=" * 80)
print()
print(f"{'Méthode':<20} {'ROUGE-1':<12} {'ROUGE-2':<12} {'ROUGE-L':<12} {'Temps (s)':<12}")
print("-" * 80)

for name, results in [
    ("Lead-3", lead3_results),
    ("TF-IDF", tfidf_results),
    ("TextRank", textrank_results),
    ("mT5 (Abstractif)", mt5_results)
]:
    r1 = results["aggregate"]["rouge1"]
    r2 = results["aggregate"]["rouge2"]
    rl = results["aggregate"]["rougeL"]
    time_total = results["aggregate"]["total_time"]
    
    print(f"{name:<20} {r1:<12.4f} {r2:<12.4f} {rl:<12.4f} {time_total:<12.2f}")

print()
print("=" * 80)
print("ÉVALUATION COMPLÈTE TERMINÉE")
print("=" * 80)
print(f"\nTous les résultats sauvegardés dans: {RESULTS_DIR}")
print(f"Fichier de comparaison: {comparison_file.name}")

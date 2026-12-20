#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Validation automatique du résumé hiérarchique sur Plycopie.pdf.

Ce script:
1. Charge Plycopie.pdf avec le pipeline de prétraitement
2. Génère un résumé complet avec abstractive_summarize_auto()
3. Enregistre les résultats dans results/
4. Produit un rapport de validation détaillé
"""

import sys
import time
import json
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing.pipeline import preprocess_document
from src.summarization.abstractive import (
    abstractive_summarize_auto,
    chunk_text_by_tokens,
    load_abstractive_model
)

print("=" * 80)
print("VALIDATION AUTOMATIQUE - RÉSUMÉ HIÉRARCHIQUE DE PLYCOPIE.PDF")
print("=" * 80)
print(f"\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Initialiser les résultats
validation_results = {
    "metadata": {
        "date": datetime.now().isoformat(),
        "document": "data/Plycopie.pdf",
        "method": "abstractive_summarize_auto (hierarchical map-reduce)"
    },
    "document_stats": {},
    "processing": {},
    "summary": "",
    "errors": []
}

try:
    # 1. Chargement du document
    print("=" * 80)
    print("ÉTAPE 1: CHARGEMENT DU DOCUMENT")
    print("=" * 80)
    
    pdf_path = PROJECT_ROOT / "data" / "Plycopie.pdf"
    
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF non trouvé: {pdf_path}")
    
    print(f"\n📄 Chargement de {pdf_path.name}...")
    load_start = time.perf_counter()
    
    document = preprocess_document(pdf_path)
    
    load_time = time.perf_counter() - load_start
    
    validation_results["document_stats"] = {
        "characters": len(document['text']),
        "sentences": document['num_sentences'],
        "load_time": round(load_time, 2)
    }
    
    print(f"✓ Document chargé en {load_time:.2f}s:")
    print(f"  - Caractères: {len(document['text']):,}")
    print(f"  - Phrases: {document['num_sentences']:,}")
    
    # 2. Chargement du modèle
    print("\n" + "=" * 80)
    print("ÉTAPE 2: CHARGEMENT DU MODÈLE mT5")
    print("=" * 80)
    
    print("\n🔧 Chargement du modèle mT5...")
    model_start = time.perf_counter()
    
    tokenizer, model = load_abstractive_model()
    
    model_time = time.perf_counter() - model_start
    
    validation_results["processing"]["model_load_time"] = round(model_time, 2)
    
    print(f"✓ Modèle chargé en {model_time:.2f}s")
    
    # 3. Analyse des chunks
    print("\n" + "=" * 80)
    print("ÉTAPE 3: ANALYSE ET DÉCOUPAGE")
    print("=" * 80)
    
    print("\n📊 Comptage des tokens...")
    token_count = len(tokenizer.encode(document['text'], add_special_tokens=False))
    
    print(f"✓ Tokens totaux: {token_count:,}")
    
    print("\n🔪 Création des chunks...")
    chunks = chunk_text_by_tokens(document['text'], tokenizer, max_tokens=450)
    
    validation_results["processing"]["token_count"] = token_count
    validation_results["processing"]["num_chunks"] = len(chunks)
    
    print(f"✓ Chunks créés: {len(chunks)}")
    
    # Calculer les statistiques des chunks
    chunk_sizes = [len(tokenizer.encode(chunk, add_special_tokens=False)) for chunk in chunks]
    
    validation_results["processing"]["chunk_stats"] = {
        "min_tokens": min(chunk_sizes),
        "max_tokens": max(chunk_sizes),
        "avg_tokens": round(sum(chunk_sizes) / len(chunk_sizes), 1)
    }
    
    print(f"\nStatistiques des chunks:")
    print(f"  - Tokens min: {min(chunk_sizes)}")
    print(f"  - Tokens max: {max(chunk_sizes)}")
    print(f"  - Tokens moyen: {sum(chunk_sizes) / len(chunk_sizes):.1f}")
    
    estimated_time = len(chunks) * 8 / 60
    print(f"\n⏱️  Temps estimé: ~{estimated_time:.1f} minutes")
    
    # 4. Génération du résumé
    print("\n" + "=" * 80)
    print("ÉTAPE 4: GÉNÉRATION DU RÉSUMÉ HIÉRARCHIQUE")
    print("=" * 80)
    print("\n🚀 Lancement du résumé complet...")
    print("(Cela prendra plusieurs minutes sur CPU)\n")
    
    summary_start = time.perf_counter()
    
    summary = abstractive_summarize_auto(
        document['text'],
        tokenizer=tokenizer,
        model=model
    )
    
    summary_time = time.perf_counter() - summary_start
    
    validation_results["processing"]["summary_time"] = round(summary_time, 2)
    validation_results["processing"]["summary_time_minutes"] = round(summary_time / 60, 2)
    validation_results["summary"] = summary
    
    print("\n✓ Résumé généré avec succès!")
    print(f"⏱️  Temps total: {summary_time:.1f}s ({summary_time/60:.1f} minutes)")
    
    # 5. Analyse du résumé
    print("\n" + "=" * 80)
    print("ÉTAPE 5: ANALYSE DU RÉSUMÉ")
    print("=" * 80)
    
    summary_tokens = len(tokenizer.encode(summary, add_special_tokens=False))
    summary_words = len(summary.split())
    summary_chars = len(summary)
    
    validation_results["summary_stats"] = {
        "characters": summary_chars,
        "words": summary_words,
        "tokens": summary_tokens,
        "compression_ratio": round(len(document['text']) / summary_chars, 1)
    }
    
    print(f"\n📝 Statistiques du résumé:")
    print(f"  - Caractères: {summary_chars}")
    print(f"  - Mots: {summary_words}")
    print(f"  - Tokens: {summary_tokens}")
    print(f"  - Taux de compression: {len(document['text']) / summary_chars:.1f}×")
    
    # 6. Affichage du résumé
    print("\n" + "=" * 80)
    print("RÉSUMÉ GÉNÉRÉ")
    print("=" * 80)
    print(f"\n{summary}")
    print("\n" + "=" * 80)
    
    validation_results["status"] = "success"
    
except Exception as e:
    print(f"\n❌ ERREUR: {type(e).__name__}: {e}")
    validation_results["status"] = "failed"
    validation_results["errors"].append({
        "type": str(type(e).__name__),
        "message": str(e)
    })
    import traceback
    traceback.print_exc()

# 7. Sauvegarde des résultats
print("\n" + "=" * 80)
print("ÉTAPE 6: SAUVEGARDE DES RÉSULTATS")
print("=" * 80)

results_dir = PROJECT_ROOT / "results"
results_dir.mkdir(exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Sauvegarder le JSON complet
json_file = results_dir / f"plycopie_summary_{timestamp}.json"
with open(json_file, "w", encoding="utf-8") as f:
    json.dump(validation_results, f, ensure_ascii=False, indent=2)

print(f"\n✓ Résultats sauvegardés: {json_file.name}")

# Sauvegarder le résumé seul en TXT
if validation_results.get("summary"):
    txt_file = results_dir / f"plycopie_summary_{timestamp}.txt"
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write("RÉSUMÉ AUTOMATIQUE DE PLYCOPIE.PDF\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Méthode: Hierarchical Map-Reduce (mT5)\n")
        f.write(f"Document: data/Plycopie.pdf\n\n")
        f.write("=" * 80 + "\n")
        f.write("RÉSUMÉ\n")
        f.write("=" * 80 + "\n\n")
        f.write(validation_results["summary"])
        f.write("\n\n" + "=" * 80 + "\n")
        f.write("STATISTIQUES\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Document:\n")
        f.write(f"  - Caractères: {validation_results['document_stats']['characters']:,}\n")
        f.write(f"  - Phrases: {validation_results['document_stats']['sentences']:,}\n")
        f.write(f"  - Tokens: {validation_results['processing']['token_count']:,}\n")
        f.write(f"\nTraitement:\n")
        f.write(f"  - Chunks: {validation_results['processing']['num_chunks']}\n")
        f.write(f"  - Temps: {validation_results['processing']['summary_time_minutes']} minutes\n")
        f.write(f"\nRésumé:\n")
        f.write(f"  - Caractères: {validation_results['summary_stats']['characters']}\n")
        f.write(f"  - Mots: {validation_results['summary_stats']['words']}\n")
        f.write(f"  - Compression: {validation_results['summary_stats']['compression_ratio']}×\n")
    
    print(f"✓ Résumé TXT sauvegardé: {txt_file.name}")

# 8. Résumé final
print("\n" + "=" * 80)
print("VALIDATION TERMINÉE")
print("=" * 80)

if validation_results["status"] == "success":
    print("\n✅ SUCCÈS - Résumé hiérarchique généré avec succès")
    print(f"\n📂 Fichiers créés:")
    print(f"  - {json_file}")
    print(f"  - {txt_file}")
    print(f"\n📊 Résumé des performances:")
    print(f"  - Chunks traités: {validation_results['processing']['num_chunks']}")
    print(f"  - Temps total: {validation_results['processing']['summary_time_minutes']} minutes")
    print(f"  - Taux de compression: {validation_results['summary_stats']['compression_ratio']}×")
else:
    print("\n❌ ÉCHEC - Erreurs rencontrées pendant le traitement")
    print(f"\n📂 Fichier créé:")
    print(f"  - {json_file} (contient les détails de l'erreur)")

print("\n" + "=" * 80)
print("FIN DE LA VALIDATION")
print("=" * 80)

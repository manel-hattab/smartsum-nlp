#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test du résumé hiérarchique sur un document long (Plycopie.pdf).

Ce script:
1. Charge Plycopie.pdf
2. Estime le nombre de chunks nécessaires
3. Affiche un résumé avec la nouvelle approche hiérarchique
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing.pipeline import preprocess_document
from src.summarization.abstractive import (
    abstractive_summarize_auto,
    chunk_text_by_tokens,
    load_abstractive_model
)

print("=" * 80)
print("TEST DE RÉSUMÉ HIÉRARCHIQUE SUR DOCUMENT LONG")
print("=" * 80)

# 1. Chargement du document
print("\n📄 Chargement de Plycopie.pdf...")
pdf_path = PROJECT_ROOT / "data" / "Plycopie.pdf"

document = preprocess_document(pdf_path)

print(f"✓ Document chargé:")
print(f"  - Caractères: {len(document['text']):,}")
print(f"  - Phrases: {document['num_sentences']}")

# 2. Estimation du nombre de chunks
print("\n📊 Estimation du nombre de chunks...")
print("Chargement du tokenizer...")

tokenizer, model = load_abstractive_model()

# Compter les tokens
token_count = len(tokenizer.encode(document['text'], add_special_tokens=False))
print(f"✓ Tokens totaux: {token_count:,}")

# Estimer le nombre de chunks (450 tokens par chunk)
estimated_chunks = (token_count + 449) // 450
print(f"✓ Chunks estimés: {estimated_chunks} (à 450 tokens/chunk)")

# Calculer le temps estimé
# ~8 secondes par chunk + temps de combinaison
estimated_time_minutes = (estimated_chunks * 8) / 60
print(f"✓ Temps estimé: ~{estimated_time_minutes:.1f} minutes sur CPU")

# 3. Créer les chunks réels pour vérification
print("\n🔪 Création des chunks réels...")
chunks = chunk_text_by_tokens(document['text'], tokenizer, max_tokens=450)
print(f"✓ Chunks réels créés: {len(chunks)}")

# Afficher les tailles
print("\nDistribution des tailles de chunks:")
for i, chunk in enumerate(chunks[:5], 1):  # Afficher les 5 premiers
    chunk_tokens = len(tokenizer.encode(chunk, add_special_tokens=False))
    chunk_chars = len(chunk)
    print(f"  Chunk {i}: {chunk_tokens} tokens, {chunk_chars} caractères")

if len(chunks) > 5:
    print(f"  ... ({len(chunks) - 5} autres chunks)")

# Afficher un aperçu du premier chunk
print(f"\n📝 Aperçu du chunk 1 (premiers 200 caractères):")
print(chunks[0][:200] + "...")

# 4. Demander confirmation avant de résumer
print("\n" + "=" * 80)
print(f"⚠️  AVERTISSEMENT: Le résumé complet prendra ~{estimated_time_minutes:.1f} minutes")
print("=" * 80)

user_input = input("\nVoulez-vous continuer avec le résumé complet? (oui/non): ").strip().lower()

if user_input in ['oui', 'o', 'yes', 'y']:
    print("\n🚀 Lancement du résumé hiérarchique...")
    print("(Cela peut prendre plusieurs minutes sur CPU)\n")
    
    start_time = time.perf_counter()
    
    summary = abstractive_summarize_auto(
        document['text'],
        tokenizer=tokenizer,
        model=model
    )
    
    elapsed = time.perf_counter() - start_time
    
    print("\n" + "=" * 80)
    print("✅ RÉSUMÉ GÉNÉRÉ")
    print("=" * 80)
    print(summary)
    print("\n" + "=" * 80)
    print(f"⏱️  Temps total: {elapsed:.1f} secondes ({elapsed/60:.1f} minutes)")
    print("=" * 80)
else:
    print("\n❌ Résumé annulé par l'utilisateur.")
    print("\nPour tester rapidement, vous pouvez:")
    print("1. Utiliser un document plus court")
    print("2. Résumer seulement les premiers chunks")
    print("3. Utiliser les méthodes extractives (Lead-3, TF-IDF, TextRank)")

print("\n✓ Test terminé.")

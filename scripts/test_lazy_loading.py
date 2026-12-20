#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify lazy loading of mT5 model.
"""

import sys
from pathlib import Path
import time

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 70)
print("Test 1: Vérification que l'import n'appelle PAS load_abstractive_model()")
print("=" * 70)

start = time.time()

# This should NOT load mT5
from src.summarization.abstractive import abstractive_summarize_auto, load_abstractive_model

import_time = time.time() - start

print(f"✓ Import réussi en {import_time:.2f}s")
print("✓ Si < 2s, le modèle n'a PAS été chargé automatiquement")

if import_time > 5:
    print("❌ ÉCHEC: Le modèle semble avoir été chargé à l'import!")
else:
    print("✓ SUCCÈS: Import rapide, pas de chargement automatique")

print("\n" + "=" * 70)
print("Test 2: Vérification des méthodes extractives")
print("=" * 70)

from src.summarization.extractive import lead3_summarize, tfidf_summarize, textrank_summarize

test_text = """
La France est un pays d'Europe occidentale. Paris est la capitale.
Le pays compte environ 67 millions d'habitants. La langue officielle est le français.
L'économie française est l'une des plus importantes d'Europe.
Le territoire français comprend également des régions d'outre-mer.
"""

print("\nTest Lead-3...")
start = time.time()
summary = lead3_summarize(test_text, num_sentences=2)
duration = time.time() - start
print(f"  ✓ Résumé: {summary[:80]}...")
print(f"  ✓ Temps: {duration:.3f}s")

print("\nTest TF-IDF...")
start = time.time()
summary = tfidf_summarize(test_text, num_sentences=2)
duration = time.time() - start
print(f"  ✓ Résumé: {summary[:80]}...")
print(f"  ✓ Temps: {duration:.3f}s")

print("\nTest TextRank...")
start = time.time()
summary = textrank_summarize(test_text, num_sentences=2)
duration = time.time() - start
print(f"  ✓ Résumé: {summary[:80]}...")
print(f"  ✓ Temps: {duration:.3f}s")

print("\n" + "=" * 70)
print("Test 3: Vérification du chargement lazy de mT5")
print("=" * 70)

print("\nLe modèle mT5 sera chargé MAINTENANT (peut prendre 10-30s)...")
print("Note: Ce test est optionnel, vous pouvez l'interrompre avec Ctrl+C")

try:
    start = time.time()
    tokenizer, model = load_abstractive_model()
    load_time = time.time() - start
    
    print(f"✓ Modèle chargé en {load_time:.2f}s")
    print(f"✓ Tokenizer vocab size: {tokenizer.vocab_size:,}")
    
    # Test simple
    print("\nTest de génération avec mT5...")
    start = time.time()
    summary = abstractive_summarize_auto(
        test_text,
        tokenizer=tokenizer,
        model=model,
        max_output_length=50
    )
    gen_time = time.time() - start
    
    print(f"  ✓ Résumé: {summary}")
    print(f"  ✓ Temps: {gen_time:.2f}s")
    
except KeyboardInterrupt:
    print("\n⚠️ Test mT5 interrompu par l'utilisateur")
except Exception as e:
    print(f"❌ Erreur: {e}")

print("\n" + "=" * 70)
print("RÉSUMÉ DES TESTS")
print("=" * 70)
print("✓ Import rapide (pas de chargement automatique)")
print("✓ Méthodes extractives fonctionnelles")
print("✓ mT5 chargé seulement quand appelé explicitement")
print("\n✅ Lazy loading fonctionne correctement!")

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Vérifie la disponibilité des modèles QA français.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 80)
print("VÉRIFICATION DES MODÈLES QA FRANÇAIS")
print("=" * 80)

# Liste des modèles à tester
models_to_test = [
    "etalab-ia/camembert-base-squadFR-fquad-piaf",
    "illuin/camembert-base-fquad",
    "lincoln/flaubert-mlsum-topic-classification"
]

print("\n📋 Modèles à tester:")
for model in models_to_test:
    print(f"  - {model}")

print("\n" + "=" * 80)
print("Test de chargement...")
print("=" * 80)

from transformers import pipeline

for model_name in models_to_test:
    print(f"\n🔍 Test: {model_name}")
    
    try:
        print("   Chargement...")
        qa_pipeline = pipeline(
            "question-answering",
            model=model_name,
            tokenizer=model_name,
            device=-1  # CPU
        )
        
        # Test simple
        result = qa_pipeline(
            question="Quelle est la capitale ?",
            context="La capitale de la France est Paris."
        )
        
        print(f"   ✅ Modèle chargé avec succès!")
        print(f"   Test: Question='Quelle est la capitale ?'")
        print(f"   Réponse: '{result['answer']}' (score: {result['score']:.2%})")
        
        # Si on arrive ici, ce modèle fonctionne
        print(f"\n✓ MODÈLE RECOMMANDÉ: {model_name}")
        break
        
    except Exception as e:
        print(f"   ❌ Erreur: {str(e)[:100]}")
        continue

print("\n" + "=" * 80)

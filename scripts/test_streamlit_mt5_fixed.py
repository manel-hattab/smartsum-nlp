#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test rapide pour vérifier que le modèle mT5 charge correctement
avec les nouvelles configurations.
"""

import sys
from pathlib import Path

# Ajouter le projet au path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=== Test du fix mT5 ===\n", flush=True)

# Test 1: Vérifier que sentencepiece est installé
print("Test 1: Vérification de sentencepiece", flush=True)
try:
    import sentencepiece as spm
    print(f"  ✓ sentencepiece {spm.__version__} installé", flush=True)
except ImportError:
    print("  ✗ sentencepiece n'est pas installé!", flush=True)
    print("  Installez-le avec: pip install sentencepiece", flush=True)
    sys.exit(1)

# Test 2: Charger le modèle avec la nouvelle fonction
print("\nTest 2: Chargement avec load_abstractive_model()", flush=True)
try:
    from src.summarization.abstractive import load_abstractive_model
    
    tokenizer, model = load_abstractive_model()
    print("  ✓ Modèle chargé avec succès", flush=True)
    
except Exception as e:
    print(f"  ✗ Erreur: {type(e).__name__}: {e}", flush=True)
    sys.exit(1)

# Test 3: Génération de résumé
print("\nTest 3: Génération de résumé", flush=True)
try:
    from src.summarization.abstractive import abstractive_summarize
    
    test_text = """
    La France est un pays d'Europe occidentale avec plusieurs villes importantes.
    Paris est la capitale et la plus grande ville du pays.
    Lyon, Marseille et Toulouse sont d'autres grandes villes françaises.
    Le pays est connu pour sa culture, sa gastronomie et son histoire riche.
    """
    
    summary = abstractive_summarize(
        test_text,
        max_output_length=50,
        tokenizer=tokenizer,
        model=model
    )
    
    print(f"  Texte original: {len(test_text.split())} mots", flush=True)
    print(f"  Résumé: {summary}", flush=True)
    print(f"  Résumé: {len(summary.split())} mots", flush=True)
    print("  ✓ Résumé généré avec succès", flush=True)
    
except Exception as e:
    print(f"  ✗ Erreur: {type(e).__name__}: {e}", flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Vérifier les variables d'environnement
print("\nTest 4: Variables d'environnement configurées", flush=True)
import os
print(f"  TOKENIZERS_PARALLELISM: {os.environ.get('TOKENIZERS_PARALLELISM', 'non défini')}", flush=True)

import torch
print(f"  torch.get_num_threads(): {torch.get_num_threads()}", flush=True)
print(f"  torch.get_num_interop_threads(): {torch.get_num_interop_threads()}", flush=True)

print("\n=== Tous les tests réussis ===", flush=True)
print("\nLe modèle mT5 devrait maintenant fonctionner dans Streamlit.", flush=True)
print("\nPour lancer l'application:", flush=True)
print("  streamlit run app/smartsum_app.py", flush=True)

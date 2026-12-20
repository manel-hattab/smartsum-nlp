#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test des imports nécessaires pour l'application Streamlit.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 70)
print("TEST DES IMPORTS POUR STREAMLIT")
print("=" * 70)

errors = []

# Test 1: Streamlit
print("\n1. Test import Streamlit...")
try:
    import streamlit as st
    print(f"   ✓ Streamlit version: {st.__version__}")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("streamlit")

# Test 2: Preprocessing
print("\n2. Test modules preprocessing...")
try:
    from src.preprocessing.pipeline import preprocess_document
    print("   ✓ preprocess_document importé")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("preprocessing")

# Test 3: Summarization extractive
print("\n3. Test résumés extractifs...")
try:
    from src.summarization.extractive import (
        lead3_summarize,
        tfidf_summarize,
        textrank_summarize
    )
    print("   ✓ Méthodes extractives importées")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("extractive")

# Test 4: Summarization abstractive
print("\n4. Test résumé abstractif...")
try:
    from src.summarization.abstractive import (
        abstractive_summarize_auto,
        load_abstractive_model
    )
    print("   ✓ Méthodes abstractives importées")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("abstractive")

# Test 5: RAG Pipeline
print("\n5. Test RAG Pipeline...")
try:
    from src.qa.rag_pipeline import RAGPipeline
    print("   ✓ RAGPipeline importé")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("rag")

# Test 6: Dépendances
print("\n6. Test dépendances...")
try:
    import torch
    print(f"   ✓ PyTorch version: {torch.__version__}")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("torch")

try:
    import transformers
    print(f"   ✓ Transformers version: {transformers.__version__}")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("transformers")

try:
    import sklearn
    print(f"   ✓ Scikit-learn version: {sklearn.__version__}")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("sklearn")

try:
    import spacy
    print(f"   ✓ Spacy version: {spacy.__version__}")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("spacy")

try:
    import fitz  # PyMuPDF
    print(f"   ✓ PyMuPDF version: {fitz.version[0]}")
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("pymupdf")

# Test 7: Test rapide fonctionnel
print("\n7. Test fonctionnel rapide...")
try:
    # Test preprocessing
    test_text = "Ceci est une phrase de test. Voici une seconde phrase."
    from src.preprocessing.text_cleaner import clean_text
    from src.preprocessing.sentence_splitter import split_sentences
    
    cleaned = clean_text(test_text)
    sentences = split_sentences(cleaned)
    
    assert len(sentences) == 2
    print("   ✓ Preprocessing fonctionne")
    
except Exception as e:
    print(f"   ✗ Erreur: {e}")
    errors.append("functional")

# Résumé
print("\n" + "=" * 70)
if not errors:
    print("✅ TOUS LES TESTS PASSENT - Application prête à démarrer")
    print("\nPour lancer l'application:")
    print("  Windows: run_smartsum.bat")
    print("  Linux/Mac: ./run_smartsum.sh")
    print("  Manuel: streamlit run app/smartsum_app.py")
else:
    print(f"❌ {len(errors)} ERREUR(S) DÉTECTÉE(S)")
    print("\nModules avec erreurs:")
    for err in errors:
        print(f"  - {err}")
    print("\nSolutions:")
    print("  1. Vérifier que l'environnement virtuel est activé")
    print("  2. Réinstaller les dépendances: pip install -r requirements.txt")
    print("  3. Vérifier Python 3.11")

print("=" * 70)

sys.exit(0 if not errors else 1)

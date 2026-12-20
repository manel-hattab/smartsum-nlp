#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test de debug du RAG.
"""

import sys
from pathlib import Path
import tempfile
import traceback

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

try:
    print("1. Import RAGPipeline...")
    from src.qa.rag_pipeline import RAGPipeline
    print("   OK")
    
    print("\n2. Créer document test...")
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.txt', delete=False) as f:
        f.write("Le chat s'appelle Whiskers. Il a 5 ans.")
        temp_file = f.name
    print(f"   OK: {temp_file}")
    
    print("\n3. Initialiser pipeline...")
    rag = RAGPipeline(chunk_size=2, overlap=0, top_k_retrieval=1, confidence_threshold=0.05)
    print("   OK")
    
    print("\n4. Indexer document...")
    rag.index_document(temp_file)
    print("   OK")
    
    print("\n5. Poser question...")
    print("   Question: Comment s'appelle le chat ?")
    
    result = rag.answer_question("Comment s'appelle le chat ?")
    
    print("\n6. Résultat:")
    print(f"   has_answer: {result['has_answer']}")
    print(f"   answer: {result.get('answer')}")
    print(f"   confidence: {result.get('confidence')}")
    
    print("\n✓ TEST RÉUSSI")
    
except Exception as e:
    print(f"\n✗ ERREUR: {e}")
    traceback.print_exc()

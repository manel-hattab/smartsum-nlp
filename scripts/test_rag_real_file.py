#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.qa.rag_pipeline import RAGPipeline

print("Test RAG avec fichier réel")
print("=" * 60)

rag = RAGPipeline(chunk_size=2, overlap=1, top_k_retrieval=2, confidence_threshold=0.05)

print("\n1. Indexation...")
rag.index_document("data/test_qa.txt")
print("   OK - Document indexé")

stats = rag.get_document_stats()
print(f"   Phrases: {stats['num_sentences']}")
print(f"   Chunks: {stats['retriever_metadata']['num_chunks']}")

print("\n2. Test questions...")

questions = [
    "Comment s'appelle le chat ?",
    "Quel âge a le chat ?",
    "Où dort le chat ?",
    "Qui est la propriétaire ?"
]

for q in questions:
    print(f"\nQ: {q}")
    result = rag.answer_question(q)
    
    if result['has_answer']:
        print(f"R: {result['answer']} (confiance: {result['confidence']:.1%})")
    else:
        print(f"R: Pas de réponse ({result['reason']})")

print("\n" + "=" * 60)
print("Test terminé")

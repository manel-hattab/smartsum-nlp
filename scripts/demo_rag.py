#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Démonstration simple du système RAG.

Ce script montre comment utiliser le pipeline RAG pour poser
des questions sur Plycopie.pdf.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 70)
print("DÉMONSTRATION DU SYSTÈME RAG - SmartSum")
print("=" * 70)

# Import du pipeline RAG
print("\n1. Importation du module RAG...")
from src.qa.rag_pipeline import RAGPipeline
print("   ✓ Module importé")

# Initialisation
print("\n2. Initialisation du pipeline...")
rag = RAGPipeline(
    chunk_size=3,
    overlap=1,
    top_k_retrieval=3,
    confidence_threshold=0.1
)
print("   ✓ Pipeline initialisé")

# Indexation
print("\n3. Indexation de Plycopie.pdf...")
pdf_path = PROJECT_ROOT / "data" / "Plycopie.pdf"

if not pdf_path.exists():
    print(f"   ✗ Fichier non trouvé: {pdf_path}")
    sys.exit(1)

rag.index_document(str(pdf_path))
print("   ✓ Document indexé")

stats = rag.get_document_stats()
print(f"   - Phrases: {stats['num_sentences']}")
print(f"   - Chunks: {stats['retriever_metadata']['num_chunks']}")

# Questions de démonstration
print("\n4. Questions de démonstration...")
print("=" * 70)

questions = [
    "Quel est le niveau concerné par ce polycopié ?",
    "Quel est le module d'enseignement ?",
    "Quel est le volume horaire ?"
]

for i, question in enumerate(questions, 1):
    print(f"\n📝 Question {i}: {question}")
    print("-" * 70)
    
    try:
        result = rag.answer_question(question)
        
        if result['has_answer']:
            print(f"✅ Réponse: {result['answer']}")
            print(f"   Confiance: {result['confidence']:.1%}")
            
            if result['retrieved_passages']:
                print(f"\n   📚 Passage source (pertinence: {result['retrieved_passages'][0]['relevance_score']:.1%}):")
                passage_text = result['retrieved_passages'][0]['text']
                if len(passage_text) > 150:
                    passage_text = passage_text[:150] + "..."
                print(f"   \"{passage_text}\"")
        else:
            print(f"❌ Pas de réponse")
            print(f"   Raison: {result['reason']}")
    
    except Exception as e:
        print(f"✗ Erreur: {e}")

print("\n" + "=" * 70)
print("✓ Démonstration terminée")
print("=" * 70)

print("\n💡 Pour plus d'informations:")
print("   - Architecture: docs/rag_architecture.md")
print("   - Guide d'utilisation: docs/rag_usage_guide.md")
print("   - Tests: scripts/test_rag_on_plycopie.py")

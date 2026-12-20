#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de test du système RAG sur Plycopie.pdf.

Teste le pipeline complet de Question Answering sur un document réel.
"""

import sys
from pathlib import Path
import json
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.qa.rag_pipeline import RAGPipeline


def print_separator(char="=", length=80):
    """Affiche un séparateur."""
    print(char * length)


def print_result(result: dict, show_passages: bool = True):
    """Affiche un résultat de manière formatée."""
    print(f"\n📝 Question: {result['question']}")
    print(f"{'=' * 80}")
    
    if result['has_answer']:
        print(f"✅ Réponse trouvée:")
        print(f"   → {result['answer']}")
        print(f"   Confiance: {result['confidence']:.2%}")
        
        if result.get('all_candidate_answers'):
            print(f"\n   Autres réponses possibles:")
            for i, candidate in enumerate(result['all_candidate_answers'][1:], 1):
                print(f"   {i}. {candidate['answer']} (confiance: {candidate['confidence']:.2%})")
    else:
        print(f"❌ Aucune réponse trouvée")
        print(f"   Raison: {result['reason']}")
    
    if show_passages and result['retrieved_passages']:
        print(f"\n📚 Passages sources ({len(result['retrieved_passages'])} passages):")
        for i, passage in enumerate(result['retrieved_passages'], 1):
            print(f"\n   Passage {i} (pertinence: {passage['relevance_score']:.2%}):")
            print(f"   Phrases {passage['sentence_range']}")
            text_preview = passage['text'][:200] + "..." if len(passage['text']) > 200 else passage['text']
            print(f"   \"{text_preview}\"")


def main():
    """Fonction principale."""
    print_separator()
    print("TEST DU SYSTÈME RAG SUR PLYCOPIE.PDF")
    print_separator()
    
    # Chemin du document
    pdf_path = PROJECT_ROOT / "data" / "Plycopie.pdf"
    
    if not pdf_path.exists():
        print(f"\n❌ Erreur: {pdf_path} non trouvé.")
        return
    
    print(f"\n📄 Document: {pdf_path.name}")
    
    # Initialiser le pipeline RAG
    print("\n" + "=" * 80)
    print("ÉTAPE 1: INITIALISATION DU PIPELINE RAG")
    print("=" * 80)
    
    print("\nConfiguration:")
    print("  - Chunk size: 3 phrases")
    print("  - Overlap: 1 phrase")
    print("  - Top-K retrieval: 3 passages")
    print("  - Modèle QA: CamemBERT fine-tuné sur FQuAD")
    print("  - Seuil de confiance: 10%")
    
    rag = RAGPipeline(
        chunk_size=3,
        overlap=1,
        top_k_retrieval=3,
        confidence_threshold=0.1
    )
    
    # Indexer le document
    print("\n" + "=" * 80)
    print("ÉTAPE 2: INDEXATION DU DOCUMENT")
    print("=" * 80)
    
    print("\nIndexation en cours...")
    start_time = datetime.now()
    
    rag.index_document(str(pdf_path))
    
    indexation_time = (datetime.now() - start_time).total_seconds()
    
    print(f"✓ Document indexé en {indexation_time:.2f} secondes")
    
    # Afficher les statistiques
    stats = rag.get_document_stats()
    print(f"\nStatistiques du document:")
    print(f"  - Phrases: {stats['num_sentences']:,}")
    print(f"  - Caractères: {stats['num_characters']:,}")
    print(f"  - Chunks créés: {stats['retriever_metadata']['num_chunks']}")
    print(f"  - Longueur moyenne chunk: {stats['retriever_metadata']['avg_chunk_length']:.0f} caractères")
    
    # Questions de test
    print("\n" + "=" * 80)
    print("ÉTAPE 3: QUESTIONS DE TEST")
    print("=" * 80)
    
    test_questions = [
        # Questions dont la réponse est présente
        {
            "question": "Quel est le niveau concerné par ce polycopié ?",
            "category": "Présente - Information basique"
        },
        {
            "question": "Quel est le module d'enseignement ?",
            "category": "Présente - Information basique"
        },
        {
            "question": "Quels sont les objectifs de l'enseignement ?",
            "category": "Présente - Information multiple"
        },
        {
            "question": "Quel est le volume horaire ?",
            "category": "Présente - Information numérique"
        },
        {
            "question": "Quelles sont les modalités d'évaluation ?",
            "category": "Présente - Information multiple"
        },
        
        # Questions dont la réponse est absente
        {
            "question": "Quel est le nom de l'enseignant ?",
            "category": "Absente"
        },
        {
            "question": "Quelle est la date de l'examen final ?",
            "category": "Absente"
        },
        {
            "question": "Quel est le code du module ?",
            "category": "Absente - Peut-être présente"
        },
        
        # Questions nécessitant plusieurs parties
        {
            "question": "Quelles sont les étapes de rédaction d'un rapport ?",
            "category": "Multiple parties"
        },
        {
            "question": "Comment structurer une introduction ?",
            "category": "Multiple parties"
        }
    ]
    
    results = []
    total_time = 0
    
    for i, test in enumerate(test_questions, 1):
        print(f"\n{'=' * 80}")
        print(f"QUESTION {i}/{len(test_questions)} - Catégorie: {test['category']}")
        print(f"{'=' * 80}")
        
        start_time = datetime.now()
        result = rag.answer_question(test['question'])
        question_time = (datetime.now() - start_time).total_seconds()
        
        total_time += question_time
        
        print_result(result, show_passages=True)
        print(f"\n⏱️  Temps: {question_time:.2f}s")
        
        result['category'] = test['category']
        result['processing_time'] = question_time
        results.append(result)
    
    # Résumé global
    print("\n" + "=" * 80)
    print("RÉSUMÉ GLOBAL")
    print("=" * 80)
    
    answered = sum(1 for r in results if r['has_answer'])
    not_answered = len(results) - answered
    
    print(f"\n📊 Statistiques:")
    print(f"  - Questions posées: {len(results)}")
    print(f"  - Réponses trouvées: {answered} ({answered/len(results)*100:.1f}%)")
    print(f"  - Pas de réponse: {not_answered} ({not_answered/len(results)*100:.1f}%)")
    print(f"  - Temps total: {total_time:.2f}s")
    print(f"  - Temps moyen par question: {total_time/len(results):.2f}s")
    
    # Analyse par catégorie
    print(f"\n📈 Résultats par catégorie:")
    
    categories = {}
    for result in results:
        cat = result['category']
        if cat not in categories:
            categories[cat] = {'total': 0, 'answered': 0}
        categories[cat]['total'] += 1
        if result['has_answer']:
            categories[cat]['answered'] += 1
    
    for cat, stats in categories.items():
        rate = stats['answered'] / stats['total'] * 100
        print(f"  - {cat}: {stats['answered']}/{stats['total']} ({rate:.0f}%)")
    
    # Sauvegarder les résultats
    output_dir = PROJECT_ROOT / "results"
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / "rag_plycopie_test.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'document': str(pdf_path),
            'timestamp': datetime.now().isoformat(),
            'document_stats': stats,
            'configuration': {
                'chunk_size': 3,
                'overlap': 1,
                'top_k_retrieval': 3,
                'confidence_threshold': 0.1
            },
            'results': results,
            'summary': {
                'total_questions': len(results),
                'answered': answered,
                'not_answered': not_answered,
                'total_time': total_time,
                'avg_time_per_question': total_time / len(results)
            }
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Résultats sauvegardés: {output_file}")
    
    print("\n" + "=" * 80)
    print("✓ TEST TERMINÉ")
    print("=" * 80)


if __name__ == "__main__":
    main()

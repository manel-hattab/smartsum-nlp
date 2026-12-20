#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test simple et rapide du système RAG.

Teste le pipeline complet avec un petit document texte.
"""

import sys
from pathlib import Path
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.qa.rag_pipeline import RAGPipeline


def print_separator():
    print("=" * 80)


def main():
    """Test simple du RAG."""
    print_separator()
    print("TEST RAPIDE DU SYSTÈME RAG")
    print_separator()
    
    # Créer un document de test
    print("\n1. Création d'un document de test...")
    
    test_content = """
Le chat s'appelle Whiskers et il a 5 ans.
Il aime dormir sur le canapé rouge du salon.
Whiskers mange des croquettes pour chat deux fois par jour.
Il a un collier bleu avec son nom gravé dessus.
Le vétérinaire dit que Whiskers est en excellente santé.

Marie est la propriétaire du chat.
Elle habite dans un appartement à Paris depuis 2020.
Marie travaille comme professeure de mathématiques.
Elle a adopté Whiskers quand il était un chaton.

Le jardin derrière l'appartement est petit mais ensoleillé.
Whiskers aime y chasser les papillons en été.
Il y a plusieurs fleurs plantées par Marie.
"""
    
    # Sauvegarder dans un fichier temporaire
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.txt', delete=False) as f:
        f.write(test_content)
        temp_file = f.name
    
    print(f"✓ Document créé: {Path(temp_file).name}")
    print(f"   Contenu: {len(test_content)} caractères")
    
    # Initialiser le pipeline
    print("\n2. Initialisation du pipeline RAG...")
    
    rag = RAGPipeline(
        chunk_size=2,
        overlap=1,
        top_k_retrieval=2,
        confidence_threshold=0.05
    )
    
    print("✓ Pipeline initialisé")
    
    # Indexer le document
    print("\n3. Indexation du document...")
    
    try:
        rag.index_document(temp_file)
        print("✓ Document indexé")
        
        stats = rag.get_document_stats()
        print(f"   - Phrases: {stats['num_sentences']}")
        print(f"   - Chunks: {stats['retriever_metadata']['num_chunks']}")
        
    except Exception as e:
        print(f"✗ Erreur lors de l'indexation: {e}")
        return
    
    # Poser des questions
    print("\n4. Test avec des questions...")
    print_separator()
    
    test_questions = [
        ("Comment s'appelle le chat ?", "Présente"),
        ("Quel âge a le chat ?", "Présente"),
        ("Où dort le chat ?", "Présente"),
        ("Qui est la propriétaire ?", "Présente"),
        ("Quelle est la profession de Marie ?", "Présente"),
        ("Quelle est la couleur du collier ?", "Présente"),
        ("Combien de chiens a Marie ?", "Absente"),
        ("Quel est le nom du vétérinaire ?", "Absente")
    ]
    
    results = []
    
    for question, expected in test_questions:
        print(f"\n📝 Question: {question}")
        print(f"   Réponse attendue: {expected}")
        
        try:
            result = rag.answer_question(question)
            
            if result['has_answer']:
                print(f"   ✅ Réponse: {result['answer']}")
                print(f"   Confiance: {result['confidence']:.2%}")
            else:
                print(f"   ❌ Pas de réponse")
                print(f"   Raison: {result['reason']}")
            
            results.append({
                'question': question,
                'expected': expected,
                'found': result['has_answer'],
                'answer': result.get('answer'),
                'confidence': result.get('confidence', 0)
            })
            
        except Exception as e:
            print(f"   ✗ Erreur: {e}")
            results.append({
                'question': question,
                'expected': expected,
                'found': False,
                'error': str(e)
            })
    
    # Résumé
    print("\n" + "=" * 80)
    print("RÉSUMÉ")
    print("=" * 80)
    
    present_questions = [r for r in results if r['expected'] == 'Présente']
    absent_questions = [r for r in results if r['expected'] == 'Absente']
    
    present_found = sum(1 for r in present_questions if r['found'])
    absent_not_found = sum(1 for r in absent_questions if not r['found'])
    
    print(f"\nQuestions avec réponse présente:")
    print(f"  Trouvées: {present_found}/{len(present_questions)}")
    
    print(f"\nQuestions avec réponse absente:")
    print(f"  Correctement rejetées: {absent_not_found}/{len(absent_questions)}")
    
    success_rate = (present_found + absent_not_found) / len(results) * 100
    print(f"\nTaux de réussite global: {success_rate:.1f}%")
    
    # Nettoyer
    try:
        Path(temp_file).unlink()
    except:
        pass
    
    print("\n" + "=" * 80)
    
    if success_rate >= 70:
        print("✓ TEST RÉUSSI - Le système RAG fonctionne correctement")
    else:
        print("⚠️  TEST PARTIEL - Certaines questions posent problème")
    
    print("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n\n✗ Erreur fatale: {e}")
        import traceback
        traceback.print_exc()

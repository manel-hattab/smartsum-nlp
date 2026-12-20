#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Diagnostic de la qualité du résumé hiérarchique.

Ce script analyse:
1. Les résumés des premiers, milieu et derniers chunks
2. Les résumés intermédiaires à chaque niveau de récursion
3. Où l'information est perdue
4. Pourquoi le résumé final est si générique

NE GÉNÈRE PAS DE NOUVEAU RÉSUMÉ - Analyse seulement
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.preprocessing.pipeline import preprocess_document
from src.summarization.abstractive import (
    abstractive_summarize,
    chunk_text_by_tokens,
    load_abstractive_model
)

print("=" * 80)
print("DIAGNOSTIC DE LA QUALITÉ DU RÉSUMÉ")
print("=" * 80)
print("\nCe diagnostic analysera les résumés intermédiaires sans relancer")
print("le traitement complet de 13 minutes.\n")

# 1. Charger le document
print("=" * 80)
print("ÉTAPE 1: CHARGEMENT DU DOCUMENT")
print("=" * 80)

pdf_path = PROJECT_ROOT / "data" / "Plycopie.pdf"
document = preprocess_document(pdf_path)

print(f"\n✓ Document chargé:")
print(f"  - Caractères: {len(document['text']):,}")
print(f"  - Phrases: {document['num_sentences']}")

# 2. Charger le modèle
print("\n" + "=" * 80)
print("ÉTAPE 2: CHARGEMENT DU MODÈLE")
print("=" * 80)

print("\nChargement du modèle mT5...")
tokenizer, model = load_abstractive_model()
print("✓ Modèle chargé")

# 3. Créer les chunks
print("\n" + "=" * 80)
print("ÉTAPE 3: CRÉATION DES CHUNKS")
print("=" * 80)

chunks = chunk_text_by_tokens(document['text'], tokenizer, max_tokens=450)
print(f"\n✓ {len(chunks)} chunks créés")

# 4. Analyser quelques chunks représentatifs
print("\n" + "=" * 80)
print("ÉTAPE 4: ANALYSE DE CHUNKS REPRÉSENTATIFS")
print("=" * 80)

# Sélectionner des chunks à analyser
indices_to_analyze = [0, 1, 2, 60, 61, 118, 119, 120]  # Début, milieu, fin

print(f"\nAnalyse de {len(indices_to_analyze)} chunks (premiers, milieu, derniers)")
print("Cela prendra ~1 minute...\n")

chunk_analyses = []

for i in indices_to_analyze:
    if i >= len(chunks):
        continue
    
    chunk = chunks[i]
    chunk_tokens = len(tokenizer.encode(chunk, add_special_tokens=False))
    
    # Générer le résumé de ce chunk
    summary = abstractive_summarize(
        chunk,
        tokenizer=tokenizer,
        model=model,
        max_output_length=84
    )
    
    chunk_analyses.append({
        "index": i,
        "position": "début" if i < 3 else ("milieu" if i < 100 else "fin"),
        "tokens": chunk_tokens,
        "text_preview": chunk[:200] + "..." if len(chunk) > 200 else chunk,
        "summary": summary,
        "summary_tokens": len(tokenizer.encode(summary, add_special_tokens=False))
    })
    
    print(f"Chunk {i:3d} ({chunk_analyses[-1]['position']:6s}): {chunk_tokens:3d} tokens → {chunk_analyses[-1]['summary_tokens']:2d} tokens résumé")

# 5. Afficher les résultats détaillés
print("\n" + "=" * 80)
print("ÉTAPE 5: RÉSUMÉS DES CHUNKS INDIVIDUELS")
print("=" * 80)

for analysis in chunk_analyses:
    print(f"\n{'=' * 80}")
    print(f"CHUNK {analysis['index']} ({analysis['position'].upper()})")
    print(f"{'=' * 80}")
    print(f"\nTexte original ({analysis['tokens']} tokens):")
    print(f"{analysis['text_preview']}")
    print(f"\nRésumé généré ({analysis['summary_tokens']} tokens):")
    print(f"→ {analysis['summary']}")

# 6. Simuler la combinaison de quelques résumés
print("\n" + "=" * 80)
print("ÉTAPE 6: SIMULATION DE LA COMBINAISON")
print("=" * 80)

print("\nCombinaison des 3 premiers résumés...")
combined_first_3 = " ".join([a["summary"] for a in chunk_analyses[:3]])
print(f"\nTexte combiné ({len(tokenizer.encode(combined_first_3, add_special_tokens=False))} tokens):")
print(f"{combined_first_3}")

print("\n\nRésumé de ce texte combiné:")
meta_summary = abstractive_summarize(
    combined_first_3,
    tokenizer=tokenizer,
    model=model,
    max_output_length=84
)
print(f"→ {meta_summary}")

# 7. Tester avec max_output_length différent
print("\n" + "=" * 80)
print("ÉTAPE 7: TEST AVEC max_output_length AUGMENTÉ")
print("=" * 80)

print("\nTest: Résumer chunk 0 avec max_output_length=150 (au lieu de 84)")
longer_summary = abstractive_summarize(
    chunks[0],
    tokenizer=tokenizer,
    model=model,
    max_output_length=150
)

print(f"\nRésumé avec 84 tokens max:")
print(f"→ {chunk_analyses[0]['summary']}")
print(f"\nRésumé avec 150 tokens max:")
print(f"→ {longer_summary}")
print(f"\nDifférence de longueur: {len(longer_summary)} vs {len(chunk_analyses[0]['summary'])} caractères")

# 8. Analyser le contenu réel de Plycopie
print("\n" + "=" * 80)
print("ÉTAPE 8: ANALYSE DU CONTENU RÉEL DU POLYCOPIÉ")
print("=" * 80)

print("\nContenu attendu dans Plycopie.pdf:")
expected_content = [
    "Méthodologie de recherche universitaire",
    "Rédaction académique",
    "Citations bibliographiques",
    "Rapport de projet",
    "Objectifs d'enseignement",
    "Volume horaire",
    "Contrôle continu",
    "Examen"
]

print("\nRecherche des termes clés dans les chunks...")
for term in expected_content:
    found_in = []
    for i, chunk in enumerate(chunks[:10]):  # Vérifier les 10 premiers chunks
        if term.lower() in chunk.lower():
            found_in.append(i)
    
    if found_in:
        print(f"✓ '{term}' trouvé dans chunks: {found_in}")
    else:
        print(f"✗ '{term}' non trouvé dans les 10 premiers chunks")

# 9. Résumé du diagnostic
print("\n" + "=" * 80)
print("DIAGNOSTIC FINAL")
print("=" * 80)

print("\n📊 OBSERVATIONS:")

print("\n1. RÉSUMÉS INDIVIDUELS:")
print("   - Chaque chunk génère un résumé")
print("   - Vérifier si les résumés sont spécifiques ou génériques")

print("\n2. COMBINAISON:")
print("   - Les résumés combinés forment un nouveau texte")
print("   - Ce texte est à son tour résumé")
print("   - Vérifier la perte d'information à chaque niveau")

print("\n3. LONGUEUR DE SORTIE:")
print("   - max_output_length=84 tokens (~50-70 mots)")
print("   - Peut être insuffisant pour préserver les détails")

print("\n4. MODÈLE mT5:")
print("   - Entraîné sur XL-Sum (articles BBC)")
print("   - Peut avoir un biais vers la généralisation")

print("\n✓ Diagnostic terminé - Consulter les résultats ci-dessus")


import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.summarization.abstractive import (
    abstractive_summarize,
    load_abstractive_model
)

# Passage réel extrait de Plycopie.pdf
sample_text = """
Le module « Méthodologie de la recherche universitaire » va offrir aux étudiants de la
3ème année licence, une opportunité de se familiariser avec le monde de la recherche
scientifique dans plusieurs disciplines : sciences du langage, didactique, littérature.
Ce module annuel est partagé en deux semestres. Dans le premier, l’objectif est de permettre à
l’étudiant de connaitre les techniques de base de l’exploitation des éléments qui vont lui
permettre de se rapprocher de la recherche scientifique dans les différents domaines. Dans
le second, l’objectif serait de s’initier à la pratique de la recherche qui va lui permettre
d’aborder des sujets variés dans les études de Master et de Doctorat.

Ce polycopié est un document pédagogique destiné aux étudiants de la 3ème année
universitaire, filière de français qui s’inscrit dans l’unité d’enseignement de méthodologie.
Il se compose de deux volets, le premier est consacré au semestre 5, nous trouverons un
ensemble de travaux dirigés avec exercices d’application afin d’initier les étudiants à
connaitre et exploiter les outils méthodologiques liés à la recherche scientifique.

Le deuxième volet de ce polycopié est consacré aux notions clés de la
recherche scientifique. L’étudiant aura l’occasion de se familiariser avec les étapes
de la recherche dans différentes spécialités.
"""

print("=" * 70)
print("TEST DE RÉSUMÉ ABSTRACTIF SUR UN TEXTE UNIVERSITAIRE")
print("=" * 70)

print("\nTexte envoyé au modèle :")
print(sample_text)

print("\nChargement du modèle...")
load_start = time.perf_counter()

load_abstractive_model()

load_time = time.perf_counter() - load_start
print(f"Temps de chargement : {load_time:.2f} secondes")

print("\nGénération du résumé...")
start = time.perf_counter()

summary = abstractive_summarize(sample_text)

generation_time = time.perf_counter() - start

print("\n" + "=" * 70)
print("RÉSUMÉ GÉNÉRÉ PAR mT5")
print("=" * 70)

print(summary)

print(f"\nTemps de génération : {generation_time:.2f} secondes")
print("\nTest terminé.")

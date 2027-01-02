"""
Étape 2a : résumé extractif.
On choisit les phrases les plus importantes, sans les modifier.
"""

import networkx as nx
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.preprocessing import keywords


# ---------- Notes données aux phrases ----------

def _tfidf_matrix(sentences: list[str]):
    """Une ligne par phrase, une colonne par mot-clé."""
    return TfidfVectorizer(analyzer=keywords).fit_transform(sentences)


def tfidf_scores(sentences: list[str]) -> np.ndarray:
    """Note d'une phrase = somme des poids TF-IDF de ses mots-clés."""
    return np.asarray(_tfidf_matrix(sentences).sum(axis=1)).ravel()


def textrank_scores(sentences: list[str]) -> np.ndarray:
    """
    Relie les phrases qui se ressemblent, puis applique PageRank :
    une phrase proche de beaucoup d'autres est considérée comme centrale.
    """
    similarity = cosine_similarity(_tfidf_matrix(sentences))
    np.fill_diagonal(similarity, 0)
    similarity[similarity < 0.1] = 0  # ressemblance trop faible : pas de lien
    ranks = nx.pagerank(nx.from_numpy_array(similarity))
    return np.array([ranks[i] for i in range(len(sentences))])


# ---------- Résumés ----------

def lead(sentences: list[str], n: int = 3) -> str:
    """Baseline : les n premières phrases du document."""
    return " ".join(sentences[:n])


def _summarize(sentences: list[str], n: int, scores_function) -> str:
    """Garde les n phrases les mieux notées, dans l'ordre du document."""
    if len(sentences) <= n:
        return " ".join(sentences)
    try:
        scores = scores_function(sentences)
    except ValueError:  # aucun mot-clé dans le texte
        return lead(sentences, n)
    best = np.argsort(-scores, kind="stable")[:n]
    return " ".join(sentences[i] for i in sorted(best))


def tfidf(sentences: list[str], n: int = 3) -> str:
    return _summarize(sentences, n, tfidf_scores)


def textrank(sentences: list[str], n: int = 3) -> str:
    return _summarize(sentences, n, textrank_scores)

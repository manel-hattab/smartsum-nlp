
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import networkx as nx


# Chargement du modèle français spaCy
nlp = spacy.load("fr_core_news_md")


def lead3_summarize(text: str, num_sentences: int = 3) -> str:
    """
    Génère un résumé extractif en sélectionnant
    les premières phrases du texte.

    Args:
        text: Texte original en français.
        num_sentences: Nombre de phrases à inclure (par défaut 3).

    Returns:
        Résumé composé des premières phrases.
    """

    if not text or not text.strip():
        return ""

    doc = nlp(text)

    sentences = [
        sentence.text.strip()
        for sentence in doc.sents
        if sentence.text.strip()
    ]

    summary = " ".join(sentences[:num_sentences])

    return summary


def tfidf_summarize(text: str, num_sentences: int = 3) -> str:
    """
    Génère un résumé extractif en sélectionnant les phrases
    avec les scores TF-IDF les plus élevés.

    Args:
        text: Texte original en français.
        num_sentences: Nombre de phrases à inclure dans le résumé.

    Returns:
        Résumé composé des phrases avec les meilleurs scores TF-IDF.
    """

    if not text or not text.strip():
        return ""

    doc = nlp(text)

    sentences = [
        sentence.text.strip()
        for sentence in doc.sents
        if sentence.text.strip()
    ]

    if len(sentences) == 0:
        return ""

    if len(sentences) <= num_sentences:
        return " ".join(sentences)

    # Calculer TF-IDF pour chaque phrase
    vectorizer = TfidfVectorizer()
    
    try:
        tfidf_matrix = vectorizer.fit_transform(sentences)
    except ValueError:
        # Si toutes les phrases sont vides après tokenization
        return " ".join(sentences[:num_sentences])

    # Calculer le score de chaque phrase (somme des scores TF-IDF)
    sentence_scores = np.array(tfidf_matrix.sum(axis=1)).flatten()

    # Obtenir les indices des meilleures phrases
    top_indices = sentence_scores.argsort()[-num_sentences:][::-1]

    # Trier les indices pour garder l'ordre original
    top_indices = sorted(top_indices)

    # Construire le résumé
    summary = " ".join([sentences[i] for i in top_indices])

    return summary


def textrank_summarize(text: str, num_sentences: int = 3, similarity_threshold: float = 0.1) -> str:
    """
    Génère un résumé extractif en utilisant l'algorithme TextRank.
    
    TextRank applique PageRank sur un graphe de similarité entre phrases
    pour identifier les phrases les plus importantes.

    Args:
        text: Texte original en français.
        num_sentences: Nombre de phrases à inclure dans le résumé.
        similarity_threshold: Seuil minimum de similarité pour créer une arête (0.0 à 1.0).

    Returns:
        Résumé composé des phrases avec les meilleurs scores TextRank.
    """

    if not text or not text.strip():
        return ""

    doc = nlp(text)

    sentences = [
        sentence.text.strip()
        for sentence in doc.sents
        if sentence.text.strip()
    ]

    if len(sentences) == 0:
        return ""

    if len(sentences) <= num_sentences:
        return " ".join(sentences)

    # Calculer la matrice TF-IDF pour mesurer la similarité
    vectorizer = TfidfVectorizer()
    
    try:
        tfidf_matrix = vectorizer.fit_transform(sentences)
    except ValueError:
        # Si toutes les phrases sont vides après tokenization
        return " ".join(sentences[:num_sentences])

    # Calculer la matrice de similarité cosinus
    similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

    # Créer un graphe NetworkX
    graph = nx.Graph()

    # Ajouter les nœuds (phrases)
    for i in range(len(sentences)):
        graph.add_node(i)

    # Ajouter les arêtes avec poids de similarité
    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):
            similarity = similarity_matrix[i][j]
            if similarity > similarity_threshold:
                graph.add_edge(i, j, weight=similarity)

    # Vérifier si le graphe a des arêtes
    if graph.number_of_edges() == 0:
        # Pas de similarité trouvée, utiliser les premières phrases
        return " ".join(sentences[:num_sentences])

    # Appliquer PageRank
    scores = nx.pagerank(graph, weight='weight')

    # Obtenir les indices des meilleures phrases
    ranked_sentences = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top_indices = [idx for idx, score in ranked_sentences[:num_sentences]]

    # Trier les indices pour garder l'ordre original
    top_indices = sorted(top_indices)

    # Construire le résumé
    summary = " ".join([sentences[i] for i in top_indices])

    return summary

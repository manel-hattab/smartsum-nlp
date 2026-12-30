"""
Module de récupération de passages pertinents (Retrieval).

Utilise TF-IDF pour indexer et retrouver les passages les plus pertinents
pour une question donnée.
"""

from typing import List, Dict, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class DocumentRetriever:
    """
    Récupère les passages pertinents d'un document basé sur une question.
    
    Utilise TF-IDF + similarité cosinus pour un retrieval rapide sur CPU.
    """
    
    def __init__(self, chunk_size: int = 3, overlap: int = 1):
        """
        Args:
            chunk_size: Nombre de phrases par chunk
            overlap: Nombre de phrases qui se chevauchent entre chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.vectorizer = None
        self.chunk_vectors = None
        self.chunks = None
        self.chunk_metadata = None
    
    def chunk_sentences(self, sentences: List[str]) -> List[Dict]:
        """
        Découpe les phrases en chunks avec métadonnées.
        
        Args:
            sentences: Liste des phrases du document
            
        Returns:
            Liste de dictionnaires contenant le texte et les métadonnées
        """
        chunks = []
        step = max(1, self.chunk_size - self.overlap)
        
        for i in range(0, len(sentences), step):
            chunk_sentences = sentences[i:i + self.chunk_size]
            
            if not chunk_sentences:
                continue
                
            chunk_text = " ".join(chunk_sentences)
            
            chunks.append({
                "text": chunk_text,
                "sentence_indices": list(range(i, i + len(chunk_sentences))),
                "start_sentence": i,
                "end_sentence": i + len(chunk_sentences) - 1,
                "num_sentences": len(chunk_sentences)
            })
        
        return chunks
    
    def index_document(self, sentences: List[str]):
        """
        Indexe un document pour le retrieval.
        
        Args:
            sentences: Liste des phrases du document
        """
        # Créer les chunks
        self.chunks = self.chunk_sentences(sentences)
        
        if not self.chunks:
            raise ValueError("Aucun chunk créé à partir des phrases.")
        
        # Extraire les textes
        chunk_texts = [chunk["text"] for chunk in self.chunks]
        
        # Créer l'index TF-IDF
        # Ajuster les paramètres selon le nombre de chunks
        num_chunks = len(chunk_texts)
        
        # Pour les petits documents, utiliser des paramètres simplifiés
        if num_chunks < 5:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=1000
            )
        else:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_df=0.85,
                min_df=1,
                max_features=5000,
                sublinear_tf=True
    )
        
        self.chunk_vectors = self.vectorizer.fit_transform(chunk_texts)
        
        self.chunk_metadata = {
            "num_chunks": len(self.chunks),
            "total_sentences": len(sentences),
            "avg_chunk_length": np.mean([len(c["text"]) for c in self.chunks])
        }
    
    def retrieve(
        self, 
        question: str, 
        top_k: int = 3,
        min_score: float = 0.0
    ) -> List[Dict]:
        """
        Récupère les chunks les plus pertinents pour une question.
        
        Args:
            question: Question posée
            top_k: Nombre de chunks à retourner
            min_score: Score minimum de similarité
            
        Returns:
            Liste de chunks avec scores, triés par pertinence
        """
        if self.vectorizer is None or self.chunk_vectors is None:
            raise ValueError("Le document doit être indexé avant le retrieval.")
        
        # Vectoriser la question
        question_vector = self.vectorizer.transform([question])
        
        # Calculer la similarité cosinus
        similarities = cosine_similarity(question_vector, self.chunk_vectors)[0]
        
        # Trier par score décroissant
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Construire les résultats
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            
            if score < min_score:
                continue
            
            chunk = self.chunks[idx].copy()
            chunk["score"] = score
            chunk["rank"] = len(results) + 1
            results.append(chunk)
        
        return results
    
    def get_context_window(
        self, 
        chunk: Dict, 
        all_sentences: List[str],
        window_size: int = 2
    ) -> str:
        """
        Récupère un contexte élargi autour d'un chunk.
        
        Args:
            chunk: Chunk à étendre
            all_sentences: Toutes les phrases du document
            window_size: Nombre de phrases à ajouter avant/après
            
        Returns:
            Texte du contexte élargi
        """
        start = max(0, chunk["start_sentence"] - window_size)
        end = min(len(all_sentences), chunk["end_sentence"] + 1 + window_size)
        
        context_sentences = all_sentences[start:end]
        return " ".join(context_sentences)

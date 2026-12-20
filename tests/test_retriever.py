"""
Tests pour le module de retrieval.
"""

import pytest
from src.qa.retriever import DocumentRetriever


class TestDocumentRetriever:
    """Tests pour DocumentRetriever."""
    
    @pytest.fixture
    def sample_sentences(self):
        """Phrases d'exemple en français."""
        return [
            "Le chat dort sur le canapé.",
            "Le chien joue dans le jardin.",
            "Marie aime lire des livres.",
            "Pierre étudie les mathématiques.",
            "Le soleil brille aujourd'hui.",
            "Il fait beau temps.",
            "Les oiseaux chantent.",
            "C'est une belle journée."
        ]
    
    @pytest.fixture
    def retriever(self):
        """Retriever avec paramètres par défaut."""
        return DocumentRetriever(chunk_size=3, overlap=1)
    
    def test_chunk_sentences_basic(self, retriever, sample_sentences):
        """Test du chunking basique."""
        chunks = retriever.chunk_sentences(sample_sentences)
        
        assert len(chunks) > 0
        assert all("text" in c for c in chunks)
        assert all("start_sentence" in c for c in chunks)
        assert all("end_sentence" in c for c in chunks)
    
    def test_chunk_size(self, retriever, sample_sentences):
        """Vérifie que les chunks respectent la taille."""
        chunks = retriever.chunk_sentences(sample_sentences)
        
        # La plupart des chunks doivent avoir la taille demandée
        for chunk in chunks[:-1]:  # Sauf peut-être le dernier
            assert chunk["num_sentences"] <= retriever.chunk_size
    
    def test_overlap(self, sample_sentences):
        """Vérifie que l'overlap fonctionne."""
        retriever = DocumentRetriever(chunk_size=3, overlap=1)
        chunks = retriever.chunk_sentences(sample_sentences)
        
        if len(chunks) >= 2:
            # Vérifier chevauchement entre chunks consécutifs
            chunk1 = chunks[0]
            chunk2 = chunks[1]
            
            # Il devrait y avoir un chevauchement
            assert chunk2["start_sentence"] < chunk1["end_sentence"] + 1
    
    def test_index_document(self, retriever, sample_sentences):
        """Test de l'indexation."""
        retriever.index_document(sample_sentences)
        
        assert retriever.chunks is not None
        assert retriever.vectorizer is not None
        assert retriever.chunk_vectors is not None
        assert retriever.chunk_metadata is not None
    
    def test_retrieve_relevant(self, retriever, sample_sentences):
        """Test du retrieval avec question pertinente."""
        retriever.index_document(sample_sentences)
        
        question = "Que fait le chat ?"
        results = retriever.retrieve(question, top_k=2)
        
        assert len(results) > 0
        assert results[0]["score"] > 0
        assert "chat" in results[0]["text"].lower()
    
    def test_retrieve_top_k(self, retriever, sample_sentences):
        """Vérifie que top_k est respecté."""
        retriever.index_document(sample_sentences)
        
        question = "météo"
        results = retriever.retrieve(question, top_k=3)
        
        assert len(results) <= 3
    
    def test_retrieve_scores_sorted(self, retriever, sample_sentences):
        """Vérifie que les résultats sont triés par score."""
        retriever.index_document(sample_sentences)
        
        question = "animaux"
        results = retriever.retrieve(question, top_k=5)
        
        if len(results) >= 2:
            scores = [r["score"] for r in results]
            assert scores == sorted(scores, reverse=True)
    
    def test_retrieve_min_score(self, retriever, sample_sentences):
        """Vérifie le filtrage par score minimum."""
        retriever.index_document(sample_sentences)
        
        question = "Que fait le chat ?"
        results = retriever.retrieve(question, top_k=10, min_score=0.5)
        
        assert all(r["score"] >= 0.5 for r in results)
    
    def test_retrieve_no_index_error(self, retriever):
        """Vérifie l'erreur si pas d'indexation."""
        with pytest.raises(ValueError, match="doit être indexé"):
            retriever.retrieve("question")
    
    def test_empty_sentences(self, retriever):
        """Test avec liste vide."""
        with pytest.raises(ValueError):
            retriever.index_document([])
    
    def test_get_context_window(self, retriever, sample_sentences):
        """Test de l'extraction de contexte élargi."""
        chunks = retriever.chunk_sentences(sample_sentences)
        
        context = retriever.get_context_window(
            chunks[0],
            sample_sentences,
            window_size=1
        )
        
        assert isinstance(context, str)
        assert len(context) > len(chunks[0]["text"])
    
    def test_french_accents(self, retriever):
        """Test avec accents français."""
        sentences = [
            "L'été est très chaud.",
            "Il y a du café à la cafétéria.",
            "Thérèse étudie à l'université.",
            "Le château est magnifique."
        ]
        
        retriever.index_document(sentences)
        results = retriever.retrieve("été chaud", top_k=1)
        
        assert len(results) > 0
        assert "été" in results[0]["text"] or "chaud" in results[0]["text"]
    
    def test_long_document(self, retriever):
        """Test avec document plus long."""
        # Générer 100 phrases
        sentences = [f"Ceci est la phrase numéro {i}." for i in range(100)]
        
        retriever.index_document(sentences)
        results = retriever.retrieve("phrase numéro 50", top_k=3)
        
        assert len(results) > 0
        assert retriever.chunk_metadata["num_chunks"] > 0

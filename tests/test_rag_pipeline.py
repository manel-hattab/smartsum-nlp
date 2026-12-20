"""
Tests pour le pipeline RAG complet.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from src.qa.rag_pipeline import RAGPipeline


class TestRAGPipeline:
    """Tests pour RAGPipeline."""
    
    @pytest.fixture
    def temp_txt_file(self, tmp_path):
        """Crée un fichier texte temporaire."""
        file_path = tmp_path / "test_doc.txt"
        content = """Le chat dort sur le canapé rouge.
Le chien joue dans le jardin vert.
Marie aime lire des livres d'histoire.
Pierre étudie les mathématiques à l'université.
Le soleil brille dans le ciel bleu.
Il fait très beau temps aujourd'hui.
Les oiseaux chantent joyeusement.
C'est une belle journée de printemps."""
        
        file_path.write_text(content, encoding="utf-8")
        return str(file_path)
    
    @pytest.fixture
    def rag_pipeline(self):
        """Pipeline RAG pour tests."""
        return RAGPipeline(
            chunk_size=2,
            overlap=1,
            top_k_retrieval=2,
            confidence_threshold=0.01
        )
    
    @pytest.fixture
    def mock_qa_model(self):
        """Mock du modèle QA."""
        with patch('src.qa.rag_pipeline.QuestionAnswerer') as mock_qa:
            mock_instance = Mock()
            mock_instance.answer_from_multiple_contexts.return_value = [
                {
                    "answer": "canapé rouge",
                    "score": 0.85,
                    "start": 20,
                    "end": 32,
                    "context_id": 0,
                    "context": "Le chat dort sur le canapé rouge."
                }
            ]
            mock_instance.has_sufficient_confidence.return_value = True
            mock_instance.model_name = "mock-model"
            mock_qa.return_value = mock_instance
            yield mock_instance
    
    def test_pipeline_initialization(self, rag_pipeline):
        """Test de l'initialisation."""
        assert rag_pipeline.retriever is not None
        assert rag_pipeline.qa_model is not None
        assert not rag_pipeline.document_indexed
    
    def test_index_document(self, rag_pipeline, temp_txt_file):
        """Test de l'indexation d'un document."""
        rag_pipeline.index_document(temp_txt_file)
        
        assert rag_pipeline.document_indexed
        assert rag_pipeline.document_text is not None
        assert rag_pipeline.document_sentences is not None
        assert len(rag_pipeline.document_sentences) > 0
    
    def test_answer_before_index_error(self, rag_pipeline):
        """Vérifie l'erreur si on répond avant d'indexer."""
        with pytest.raises(ValueError, match="Aucun document indexé"):
            rag_pipeline.answer_question("Question ?")
    
    def test_answer_question_success(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test de réponse à une question."""
        rag_pipeline.index_document(temp_txt_file)
        
        result = rag_pipeline.answer_question("Où dort le chat ?")
        
        assert "question" in result
        assert "answer" in result
        assert "confidence" in result
        assert "has_answer" in result
        assert "retrieved_passages" in result
    
    def test_answer_question_with_context(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Vérifie que les passages sources sont retournés."""
        rag_pipeline.index_document(temp_txt_file)
        
        result = rag_pipeline.answer_question(
            "Où dort le chat ?",
            return_context=True
        )
        
        assert len(result["retrieved_passages"]) > 0
        assert "text" in result["retrieved_passages"][0]
        assert "relevance_score" in result["retrieved_passages"][0]
    
    def test_answer_question_without_context(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Vérifie qu'on peut désactiver le retour des passages."""
        rag_pipeline.index_document(temp_txt_file)
        
        result = rag_pipeline.answer_question(
            "Où dort le chat ?",
            return_context=False
        )
        
        assert result["retrieved_passages"] == []
    
    def test_answer_no_retrieval(self, rag_pipeline, temp_txt_file):
        """Test quand aucun passage n'est récupéré."""
        rag_pipeline.index_document(temp_txt_file)
        
        # Question complètement hors sujet
        result = rag_pipeline.answer_question(
            "Quelle est la formule chimique du benzène ?",
            min_retrieval_score=0.9  # Seuil très élevé
        )
        
        assert not result["has_answer"]
        assert result["answer"] is None
        assert "Aucun passage pertinent" in result["reason"]
    
    def test_answer_no_qa_result(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test quand le QA ne trouve pas de réponse."""
        rag_pipeline.index_document(temp_txt_file)
        
        # Mock retourne liste vide
        mock_qa_model.answer_from_multiple_contexts.return_value = []
        
        result = rag_pipeline.answer_question("Question ?")
        
        assert not result["has_answer"]
        assert result["answer"] is None
        assert "Pas de réponse trouvée" in result["reason"]
    
    def test_answer_low_confidence(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test avec confiance insuffisante."""
        rag_pipeline.index_document(temp_txt_file)
        
        # Mock retourne réponse avec basse confiance
        mock_qa_model.answer_from_multiple_contexts.return_value = [
            {"answer": "réponse", "score": 0.05}
        ]
        mock_qa_model.has_sufficient_confidence.return_value = False
        
        result = rag_pipeline.answer_question("Question ?")
        
        assert not result["has_answer"]
        assert result["answer"] is not None  # Réponse présente mais pas fiable
        assert "Confiance insuffisante" in result["reason"]
    
    def test_batch_answer(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test de réponse à plusieurs questions."""
        rag_pipeline.index_document(temp_txt_file)
        
        questions = [
            "Où dort le chat ?",
            "Que fait le chien ?",
            "Quel temps fait-il ?"
        ]
        
        results = rag_pipeline.batch_answer(questions)
        
        assert len(results) == len(questions)
        assert all("question" in r for r in results)
        assert all("answer" in r for r in results)
    
    def test_batch_answer_before_index(self, rag_pipeline):
        """Vérifie l'erreur pour batch avant indexation."""
        with pytest.raises(ValueError, match="Aucun document indexé"):
            rag_pipeline.batch_answer(["Q1?", "Q2?"])
    
    def test_get_document_stats_no_index(self, rag_pipeline):
        """Stats sans document indexé."""
        stats = rag_pipeline.get_document_stats()
        assert stats == {}
    
    def test_get_document_stats_with_index(
        self, 
        rag_pipeline, 
        temp_txt_file
    ):
        """Stats avec document indexé."""
        rag_pipeline.index_document(temp_txt_file)
        
        stats = rag_pipeline.get_document_stats()
        
        assert "num_sentences" in stats
        assert "num_characters" in stats
        assert "retriever_metadata" in stats
        assert "model_name" in stats
        assert stats["num_sentences"] > 0
    
    def test_format_passages(self, rag_pipeline):
        """Test du formatage des passages."""
        chunks = [
            {
                "text": "Texte du chunk",
                "score": 0.85,
                "start_sentence": 0,
                "end_sentence": 2,
                "num_sentences": 3
            }
        ]
        
        formatted = rag_pipeline._format_passages(chunks)
        
        assert len(formatted) == 1
        assert "text" in formatted[0]
        assert "relevance_score" in formatted[0]
        assert "sentence_range" in formatted[0]
        assert formatted[0]["relevance_score"] == 0.85
    
    def test_min_retrieval_score(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test du filtrage par score de retrieval."""
        rag_pipeline.index_document(temp_txt_file)
        
        # Question avec score minimum élevé
        result = rag_pipeline.answer_question(
            "chat",
            min_retrieval_score=0.5
        )
        
        # Vérifier que les passages retournés ont un score >= 0.5
        for passage in result["retrieved_passages"]:
            assert passage["relevance_score"] >= 0.5
    
    def test_candidate_answers(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test des réponses candidates multiples."""
        rag_pipeline.index_document(temp_txt_file)
        
        # Mock retourne plusieurs réponses
        mock_qa_model.answer_from_multiple_contexts.return_value = [
            {"answer": "A", "score": 0.9},
            {"answer": "B", "score": 0.7},
            {"answer": "C", "score": 0.5}
        ]
        mock_qa_model.has_sufficient_confidence.return_value = True
        
        result = rag_pipeline.answer_question("Question ?")
        
        # Doit inclure les réponses candidates
        assert "all_candidate_answers" in result
        assert len(result["all_candidate_answers"]) > 0
    
    def test_french_accents_in_question(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test avec accents français dans la question."""
        rag_pipeline.index_document(temp_txt_file)
        
        result = rag_pipeline.answer_question(
            "Où est l'université ?"
        )
        
        assert "question" in result
        assert "université" in result["question"]
    
    def test_pdf_document(self, rag_pipeline, mock_qa_model):
        """Test avec un document PDF réel."""
        pdf_path = "data/Plycopie.pdf"
        
        if Path(pdf_path).exists():
            rag_pipeline.index_document(pdf_path)
            
            assert rag_pipeline.document_indexed
            assert rag_pipeline.document_sentences is not None
            
            # Test d'une question
            result = rag_pipeline.answer_question(
                "Quel est le sujet du document ?"
            )
            
            assert "answer" in result
        else:
            pytest.skip("Plycopie.pdf non disponible")
    
    def test_empty_question(
        self, 
        rag_pipeline, 
        temp_txt_file, 
        mock_qa_model
    ):
        """Test avec question vide."""
        rag_pipeline.index_document(temp_txt_file)
        
        # Question vide ou très courte
        result = rag_pipeline.answer_question("")
        
        # Doit gérer gracieusement
        assert isinstance(result, dict)
        assert "question" in result

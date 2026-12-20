"""
Tests pour le module de Question Answering.
"""

import pytest
from unittest.mock import Mock, patch
from src.qa.qa_model import QuestionAnswerer


class TestQuestionAnswerer:
    """Tests pour QuestionAnswerer."""
    
    @pytest.fixture
    def qa_model(self):
        """QA model avec seuil bas pour tests."""
        return QuestionAnswerer(confidence_threshold=0.01)
    
    @pytest.fixture
    def mock_pipeline(self):
        """Mock du pipeline HuggingFace."""
        with patch('transformers.pipeline') as mock_pipe:
            # Simuler une réponse
            mock_instance = Mock()
            mock_instance.return_value = {
                "answer": "Paris",
                "score": 0.95,
                "start": 20,
                "end": 25
            }
            mock_pipe.return_value = mock_instance
            yield mock_pipe
    
    def test_model_not_loaded_initially(self, qa_model):
        """Vérifie que le modèle n'est pas chargé au départ."""
        assert not qa_model.model_loaded
        assert qa_model.pipeline is None
    
    def test_load_model(self, qa_model, mock_pipeline):
        """Test du chargement du modèle."""
        qa_model.load_model()
        
        assert qa_model.model_loaded
        assert qa_model.pipeline is not None
        mock_pipeline.assert_called_once()
    
    def test_load_model_idempotent(self, qa_model, mock_pipeline):
        """Vérifie qu'on ne charge pas deux fois."""
        qa_model.load_model()
        qa_model.load_model()
        
        # Doit être appelé une seule fois
        assert mock_pipeline.call_count == 1
    
    def test_answer_question_basic(self, qa_model, mock_pipeline):
        """Test de réponse basique."""
        question = "Quelle est la capitale de la France ?"
        context = "La capitale de la France est Paris."
        
        answers = qa_model.answer_question(question, context)
        
        assert len(answers) > 0
        assert "answer" in answers[0]
        assert "score" in answers[0]
    
    def test_answer_question_loads_model(self, qa_model, mock_pipeline):
        """Vérifie que answer_question charge le modèle si nécessaire."""
        question = "Test ?"
        context = "Contexte de test."
        
        assert not qa_model.model_loaded
        qa_model.answer_question(question, context)
        assert qa_model.model_loaded
    
    def test_answer_question_empty_context(self, qa_model, mock_pipeline):
        """Test avec contexte vide."""
        answers = qa_model.answer_question("Question ?", "")
        assert answers == []
        
        answers = qa_model.answer_question("Question ?", "   ")
        assert answers == []
    
    def test_answer_question_confidence_threshold(self, mock_pipeline):
        """Test du filtrage par seuil de confiance."""
        # Mock avec score bas
        mock_instance = Mock()
        mock_instance.return_value = {
            "answer": "Réponse",
            "score": 0.05,
            "start": 0,
            "end": 7
        }
        mock_pipeline.return_value = mock_instance
        
        # Seuil élevé
        qa_model = QuestionAnswerer(confidence_threshold=0.5)
        qa_model.load_model()
        
        answers = qa_model.answer_question("Question ?", "Contexte.")
        
        # Score 0.05 < seuil 0.5 → filtré
        assert answers == []
    
    def test_answer_question_top_k(self, mock_pipeline):
        """Test du paramètre top_k."""
        # Mock retournant plusieurs réponses
        mock_instance = Mock()
        mock_instance.return_value = [
            {"answer": "A", "score": 0.9, "start": 0, "end": 1},
            {"answer": "B", "score": 0.7, "start": 2, "end": 3},
            {"answer": "C", "score": 0.5, "start": 4, "end": 5}
        ]
        mock_pipeline.return_value = mock_instance
        
        qa_model = QuestionAnswerer(confidence_threshold=0.01)
        qa_model.load_model()
        
        answers = qa_model.answer_question("Q?", "Context", top_k=2)
        
        # top_k=2 demandé au pipeline
        mock_instance.assert_called_once()
        call_kwargs = mock_instance.call_args[1]
        assert call_kwargs["top_k"] == 2
    
    def test_answer_question_long_context(self, qa_model, mock_pipeline):
        """Test avec contexte très long (troncature)."""
        # Contexte de 3000 caractères
        long_context = "A" * 3000
        
        answers = qa_model.answer_question("Q?", long_context)
        
        # Doit fonctionner sans erreur (troncature interne)
        # Le mock retournera toujours une réponse
        assert isinstance(answers, list)
    
    def test_answer_from_multiple_contexts(self, qa_model, mock_pipeline):
        """Test avec plusieurs contextes."""
        question = "Quelle couleur ?"
        contexts = [
            "Le ciel est bleu.",
            "L'herbe est verte.",
            "Le soleil est jaune."
        ]
        
        # Mock retourne toujours la même réponse pour simplicité
        mock_instance = Mock()
        mock_instance.return_value = {
            "answer": "bleu",
            "score": 0.8,
            "start": 0,
            "end": 4
        }
        mock_pipeline.return_value = mock_instance
        
        qa_model.load_model()
        answers = qa_model.answer_from_multiple_contexts(
            question, 
            contexts, 
            aggregate=False
        )
        
        # Doit avoir appelé le pipeline pour chaque contexte
        assert mock_instance.call_count == len(contexts)
        
        # Chaque réponse doit avoir context_id
        assert all("context_id" in a for a in answers)
    
    def test_answer_aggregation(self, mock_pipeline):
        """Test de l'agrégation des réponses identiques."""
        # Mock retourne des réponses dont certaines sont identiques
        call_count = 0
        def side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return {"answer": "Paris", "score": 0.9, "start": 0, "end": 5}
            elif call_count == 2:
                return {"answer": "paris", "score": 0.85, "start": 0, "end": 5}  # Même réponse
            else:
                return {"answer": "Lyon", "score": 0.7, "start": 0, "end": 4}
        
        mock_instance = Mock(side_effect=side_effect)
        mock_pipeline.return_value = mock_instance
        
        qa_model = QuestionAnswerer(confidence_threshold=0.01)
        qa_model.load_model()
        
        contexts = ["ctx1", "ctx2", "ctx3"]
        answers = qa_model.answer_from_multiple_contexts(
            "Question?", 
            contexts, 
            aggregate=True
        )
        
        # "Paris" et "paris" doivent être agrégées (case-insensitive)
        unique_answers = [a["answer"].lower() for a in answers]
        assert len(set(unique_answers)) == len(answers)
    
    def test_has_sufficient_confidence_true(self, qa_model):
        """Test de confiance suffisante."""
        answers = [
            {"answer": "A", "score": 0.9},
            {"answer": "B", "score": 0.5}
        ]
        
        # Seuil par défaut 0.01
        assert qa_model.has_sufficient_confidence(answers)
    
    def test_has_sufficient_confidence_false(self):
        """Test de confiance insuffisante."""
        qa_model = QuestionAnswerer(confidence_threshold=0.95)
        
        answers = [
            {"answer": "A", "score": 0.5},
            {"answer": "B", "score": 0.3}
        ]
        
        assert not qa_model.has_sufficient_confidence(answers)
    
    def test_has_sufficient_confidence_empty(self, qa_model):
        """Test avec liste vide."""
        assert not qa_model.has_sufficient_confidence([])
    
    def test_answer_question_handles_errors(self, qa_model, mock_pipeline):
        """Vérifie la gestion des erreurs."""
        # Mock qui lève une exception
        mock_instance = Mock(side_effect=Exception("Erreur modèle"))
        mock_pipeline.return_value = mock_instance
        
        qa_model.load_model()
        answers = qa_model.answer_question("Q?", "Context")
        
        # Doit retourner liste vide en cas d'erreur
        assert answers == []
    
    def test_french_characters(self, qa_model, mock_pipeline):
        """Test avec caractères français."""
        question = "Où est l'école ?"
        context = "L'école est à côté de l'église."
        
        # Doit fonctionner sans erreur
        answers = qa_model.answer_question(question, context)
        assert isinstance(answers, list)

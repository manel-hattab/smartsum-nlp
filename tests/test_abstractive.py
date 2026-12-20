"""
Tests pour le module de résumé abstractif (mT5).

Les tests rapides utilisent des mocks pour éviter de charger le modèle.
Les tests lents (@pytest.mark.slow) utilisent le vrai modèle mT5.
"""

import pytest
from unittest.mock import Mock, MagicMock


class TestChunkTextByTokens:
    """Tests pour la fonction de découpage en chunks."""
    
    def setup_method(self):
        """Configure un tokenizer mocké pour les tests rapides."""
        self.mock_tokenizer = Mock()
        # Par défaut, retourne un nombre de tokens proportionnel à la longueur
        self.mock_tokenizer.encode = lambda text, add_special_tokens=False: [0] * (len(text.split()) * 2)
    
    def test_empty_text_returns_empty_list(self):
        """Texte vide devrait retourner une liste vide."""
        from src.summarization.abstractive import chunk_text_by_tokens
        
        result = chunk_text_by_tokens("", self.mock_tokenizer, max_tokens=100)
        assert result == []
        
        result = chunk_text_by_tokens("   ", self.mock_tokenizer, max_tokens=100)
        assert result == []
    
    def test_short_text_returns_single_chunk(self):
        """Texte court devrait retourner un seul chunk."""
        from src.summarization.abstractive import chunk_text_by_tokens
        
        text = "Courte phrase."
        result = chunk_text_by_tokens(text, self.mock_tokenizer, max_tokens=100)
        
        assert len(result) == 1
        assert result[0] == text
    
    def test_respects_sentence_boundaries(self):
        """Devrait découper aux limites de phrases."""
        from src.summarization.abstractive import chunk_text_by_tokens
        
        # Tokenizer qui retourne 10 tokens par phrase
        tokenizer = Mock()
        tokenizer.encode = lambda text, add_special_tokens=False: [0] * 10
        
        text = "Phrase une. Phrase deux. Phrase trois. Phrase quatre."
        result = chunk_text_by_tokens(text, tokenizer, max_tokens=25)
        
        # Devrait créer des chunks aux limites de phrases
        assert len(result) >= 2
        for chunk in result:
            # Chaque chunk devrait se terminer par une ponctuation
            assert chunk.rstrip()[-1] in '.!?'
    
    def test_handles_long_sentence_safely(self):
        """Devrait gérer une phrase individuelle trop longue."""
        from src.summarization.abstractive import chunk_text_by_tokens
        
        # Tokenizer qui retourne beaucoup de tokens
        tokenizer = Mock()
        tokenizer.encode = lambda text, add_special_tokens=False: [0] * len(text)
        
        # Une seule très longue phrase
        long_sentence = "mot " * 1000  # 1000 mots
        result = chunk_text_by_tokens(long_sentence, tokenizer, max_tokens=100)
        
        # Devrait créer plusieurs chunks
        assert len(result) > 1
        # Aucun chunk ne devrait être vide
        assert all(chunk.strip() for chunk in result)
    
    def test_preserves_all_content(self):
        """Devrait préserver tout le contenu (pas de perte)."""
        from src.summarization.abstractive import chunk_text_by_tokens
        
        text = "Phrase un. Phrase deux. Phrase trois. Phrase quatre. Phrase cinq."
        result = chunk_text_by_tokens(text, self.mock_tokenizer, max_tokens=50)
        
        # Recombiner tous les chunks
        combined = " ".join(result)
        
        # Vérifier que toutes les phrases sont présentes
        for sentence in ["Phrase un", "Phrase deux", "Phrase trois", "Phrase quatre", "Phrase cinq"]:
            assert sentence in combined
    
    def test_no_overlapping_chunks(self):
        """Les chunks ne devraient pas se chevaucher."""
        from src.summarization.abstractive import chunk_text_by_tokens
        
        text = "Alpha. Beta. Gamma. Delta. Epsilon."
        result = chunk_text_by_tokens(text, self.mock_tokenizer, max_tokens=20)
        
        if len(result) > 1:
            # Vérifier qu'aucune phrase n'apparaît dans plusieurs chunks
            for i in range(len(result)):
                for j in range(i + 1, len(result)):
                    # Les chunks ne devraient pas avoir de contenu commun
                    assert result[i] != result[j]


class TestAbstractiveSummarize:
    """Tests pour la fonction de résumé de base."""
    
    def test_empty_text_returns_empty_string(self):
        """Texte vide devrait retourner une chaîne vide."""
        from src.summarization.abstractive import abstractive_summarize
        
        # Mock pour éviter le chargement du modèle
        mock_tokenizer = Mock()
        mock_model = Mock()
        
        result = abstractive_summarize("", tokenizer=mock_tokenizer, model=mock_model)
        assert result == ""
        
        result = abstractive_summarize("   ", tokenizer=mock_tokenizer, model=mock_model)
        assert result == ""
    
    def test_whitespace_normalization(self):
        """Devrait normaliser les espaces multiples."""
        from src.summarization.abstractive import abstractive_summarize
        
        # Mock setup
        mock_tokenizer = Mock()
        mock_model = Mock()
        
        mock_tokenizer.return_value = {"input_ids": [[1, 2]], "attention_mask": [[1, 1]]}
        mock_model.generate.return_value = [[3, 4]]
        mock_tokenizer.decode.return_value = "résumé"
        
        text = "Phrase    avec     espaces      multiples"
        result = abstractive_summarize(text, tokenizer=mock_tokenizer, model=mock_model)
        
        # Vérifier que le tokenizer a reçu du texte normalisé
        call_args = mock_tokenizer.call_args[0][0]
        assert "    " not in call_args  # Pas d'espaces multiples


class TestAbstractiveSummarizeLong:
    """Tests pour le résumé hiérarchique de documents longs."""
    
    def setup_method(self):
        """Configure des mocks pour les tests."""
        self.mock_tokenizer = Mock()
        self.mock_model = Mock()
        
        # Mock tokenizer.encode pour compter les tokens
        self.token_counts = {}
        def mock_encode(text, add_special_tokens=False):
            # Retourne un nombre de tokens proportionnel à la longueur
            return [0] * (len(text.split()) * 2)
        
        self.mock_tokenizer.encode = mock_encode
        
        # Mock pour tokenizer() call
        self.mock_tokenizer.return_value = {
            "input_ids": [[1, 2, 3]],
            "attention_mask": [[1, 1, 1]]
        }
        
        # Mock model.generate
        self.mock_model.generate.return_value = [[4, 5, 6]]
        
        # Mock tokenizer.decode
        self.mock_tokenizer.decode.return_value = "résumé court"
    
    def test_short_text_uses_direct_summarization(self):
        """Texte court devrait utiliser le résumé direct."""
        from src.summarization.abstractive import abstractive_summarize_long
        
        # Texte court (< 450 tokens)
        short_text = "Phrase courte."
        
        result = abstractive_summarize_long(
            short_text,
            tokenizer=self.mock_tokenizer,
            model=self.mock_model
        )
        
        assert isinstance(result, str)
        # Devrait avoir appelé le tokenizer (résumé direct)
        assert self.mock_tokenizer.called
    
    def test_long_text_creates_multiple_chunks(self, capsys):
        """Texte long devrait créer plusieurs chunks."""
        from src.summarization.abstractive import abstractive_summarize_long
        
        # Texte long (> 450 tokens simulés)
        long_text = "Phrase longue. " * 500  # Beaucoup de phrases
        
        result = abstractive_summarize_long(
            long_text,
            tokenizer=self.mock_tokenizer,
            model=self.mock_model
        )
        
        # Devrait retourner un résumé
        assert isinstance(result, str)
        
        # Vérifier la sortie console
        captured = capsys.readouterr()
        assert "chunks" in captured.out.lower()
    
    def test_prevents_infinite_recursion(self):
        """Devrait prévenir la récursion infinie."""
        from src.summarization.abstractive import abstractive_summarize_long
        
        # Forcer une profondeur de récursion élevée
        result = abstractive_summarize_long(
            "Texte test",
            tokenizer=self.mock_tokenizer,
            model=self.mock_model,
            _recursion_depth=11  # > 10
        )
        
        # Ne devrait pas planter, retourner un résumé
        assert isinstance(result, str)
    
    def test_empty_text_returns_empty(self):
        """Texte vide devrait retourner vide."""
        from src.summarization.abstractive import abstractive_summarize_long
        
        result = abstractive_summarize_long(
            "",
            tokenizer=self.mock_tokenizer,
            model=self.mock_model
        )
        
        assert result == ""


class TestAbstractiveSummarizeAuto:
    """Tests pour la fonction de détection automatique."""
    
    def setup_method(self):
        """Configure des mocks."""
        self.mock_tokenizer = Mock()
        self.mock_model = Mock()
        
        self.mock_tokenizer.encode = lambda text, add_special_tokens=False: [0] * (len(text.split()) * 2)
        self.mock_tokenizer.return_value = {
            "input_ids": [[1, 2]],
            "attention_mask": [[1, 1]]
        }
        self.mock_model.generate.return_value = [[3, 4]]
        self.mock_tokenizer.decode.return_value = "résumé"
    
    def test_short_text_direct_path(self):
        """Texte court devrait utiliser le chemin direct."""
        from src.summarization.abstractive import abstractive_summarize_auto
        
        short_text = "Phrase courte."
        result = abstractive_summarize_auto(
            short_text,
            tokenizer=self.mock_tokenizer,
            model=self.mock_model
        )
        
        assert isinstance(result, str)
    
    def test_long_text_hierarchical_path(self, capsys):
        """Texte long devrait utiliser le chemin hiérarchique."""
        from src.summarization.abstractive import abstractive_summarize_auto
        
        long_text = "Phrase longue. " * 500
        result = abstractive_summarize_auto(
            long_text,
            tokenizer=self.mock_tokenizer,
            model=self.mock_model
        )
        
        assert isinstance(result, str)
        
        # Devrait afficher des messages de chunking
        captured = capsys.readouterr()
        assert "chunks" in captured.out.lower() or "document" in captured.out.lower()
    
    def test_empty_text_returns_empty(self):
        """Texte vide devrait retourner vide."""
        from src.summarization.abstractive import abstractive_summarize_auto
        
        result = abstractive_summarize_auto(
            "",
            tokenizer=self.mock_tokenizer,
            model=self.mock_model
        )
        
        assert result == ""


# ============================================================================
# TESTS LENTS (avec le vrai modèle mT5)
# ============================================================================

@pytest.mark.slow
class TestAbstractiveSummarizeRealModel:
    """Tests avec le vrai modèle mT5 (marqués comme lents)."""
    
    def test_real_model_short_text(self):
        """Test avec le vrai modèle sur un texte court."""
        from src.summarization.abstractive import abstractive_summarize, load_abstractive_model
        
        tokenizer, model = load_abstractive_model()
        
        text = "La recherche scientifique permet de développer les connaissances."
        result = abstractive_summarize(text, tokenizer=tokenizer, model=model)
        
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_real_model_long_text(self):
        """Test avec le vrai modèle sur un texte long."""
        from src.summarization.abstractive import abstractive_summarize_long, load_abstractive_model
        
        tokenizer, model = load_abstractive_model()
        
        # Texte long (> 512 tokens)
        text = "Le module de méthodologie de recherche universitaire. " * 100
        result = abstractive_summarize_long(text, tokenizer=tokenizer, model=model)
        
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_real_model_auto_detection(self):
        """Test de la détection automatique avec le vrai modèle."""
        from src.summarization.abstractive import abstractive_summarize_auto, load_abstractive_model
        
        tokenizer, model = load_abstractive_model()
        
        short_text = "Une phrase courte."
        long_text = "Une phrase répétée. " * 300
        
        short_result = abstractive_summarize_auto(short_text, tokenizer=tokenizer, model=model)
        long_result = abstractive_summarize_auto(long_text, tokenizer=tokenizer, model=model)
        
        assert isinstance(short_result, str)
        assert isinstance(long_result, str)
        assert len(short_result) > 0
        assert len(long_result) > 0

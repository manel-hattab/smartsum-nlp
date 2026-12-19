
from src.summarization.extractive import lead3_summarize, tfidf_summarize, textrank_summarize


def test_lead3_returns_three_sentences():
    text = (
        "Le NLP est une branche de l'intelligence artificielle. "
        "Il permet aux machines de comprendre le langage humain. "
        "Il est utilisé dans plusieurs applications. "
        "Les modèles modernes utilisent des Transformers."
    )

    summary = lead3_summarize(text)

    assert summary != ""
    assert len(summary) > 0
    assert summary.count(".") == 3


def test_lead3_empty_text():
    assert lead3_summarize("") == ""


def test_lead3_short_text():
    text = "Le NLP est intéressant."
    assert lead3_summarize(text) == text


def test_tfidf_returns_requested_sentences():
    text = (
        "Le traitement automatique du langage naturel est fascinant. "
        "Les algorithmes modernes utilisent des réseaux de neurones profonds. "
        "Python est le langage de programmation le plus populaire. "
        "Les modèles Transformer ont révolutionné le domaine. "
        "BERT et GPT sont des exemples célèbres."
    )

    summary = tfidf_summarize(text, num_sentences=3)

    assert summary != ""
    assert len(summary) > 0
    # Le résumé doit contenir exactement 3 phrases
    assert summary.count(".") == 3


def test_tfidf_empty_text():
    assert tfidf_summarize("") == ""


def test_tfidf_short_text():
    text = "Le NLP est intéressant."
    result = tfidf_summarize(text, num_sentences=3)
    assert result == text


def test_tfidf_custom_length():
    text = (
        "Première phrase. "
        "Deuxième phrase. "
        "Troisième phrase. "
        "Quatrième phrase. "
        "Cinquième phrase."
    )

    summary = tfidf_summarize(text, num_sentences=2)
    # Le résumé doit contenir exactement 2 phrases
    assert summary.count(".") == 2


def test_textrank_returns_requested_sentences():
    text = (
        "Le traitement automatique du langage naturel est fascinant. "
        "Les algorithmes modernes utilisent des réseaux de neurones profonds. "
        "Python est le langage de programmation le plus populaire. "
        "Les modèles Transformer ont révolutionné le domaine. "
        "BERT et GPT sont des exemples célèbres."
    )

    summary = textrank_summarize(text, num_sentences=3)

    assert summary != ""
    assert len(summary) > 0
    # Le résumé doit contenir exactement 3 phrases
    assert summary.count(".") == 3


def test_textrank_empty_text():
    assert textrank_summarize("") == ""


def test_textrank_short_text():
    text = "Le NLP est intéressant."
    result = textrank_summarize(text, num_sentences=3)
    assert result == text


def test_textrank_custom_length():
    text = (
        "Première phrase importante. "
        "Deuxième phrase importante. "
        "Troisième phrase importante. "
        "Quatrième phrase importante. "
        "Cinquième phrase importante."
    )

    summary = textrank_summarize(text, num_sentences=2)
    # Le résumé doit contenir exactement 2 phrases
    assert summary.count(".") == 2

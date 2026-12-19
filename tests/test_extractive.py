
from src.summarization.extractive import lead3_summarize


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

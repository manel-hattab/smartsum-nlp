
from src.preprocessing.sentence_splitter import split_sentences


def test_split_three_sentences():
    text = (
        "Le NLP est intéressant. "
        "Il permet aux machines de comprendre le langage humain. "
        "Il est utilisé dans plusieurs domaines."
    )

    result = split_sentences(text)

    assert len(result) == 3


def test_split_empty_text():
    assert split_sentences("") == []


def test_split_one_sentence():
    text = "Le traitement automatique du langage naturel est fascinant."

    result = split_sentences(text)

    assert len(result) == 1
    assert result[0] == text


def test_split_preserves_sentence_order():
    text = "Première phrase. Deuxième phrase. Troisième phrase."

    result = split_sentences(text)

    assert result[0].startswith("Première")
    assert result[1].startswith("Deuxième")
    assert result[2].startswith("Troisième")

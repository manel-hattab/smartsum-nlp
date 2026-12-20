
from src.preprocessing.text_cleaner import clean_text


def test_clean_empty_text():
    assert clean_text("") == ""


def test_clean_multiple_spaces():
    text = "Bonjour     tout    le monde."
    result = clean_text(text)

    assert result == "Bonjour tout le monde."


def test_clean_multiple_newlines():
    text = "Première phrase.\n\n\n\nDeuxième phrase."
    result = clean_text(text)

    assert result == "Première phrase.\n\nDeuxième phrase."


def test_clean_preserves_french_accents():
    text = "L'intelligence artificielle évolue rapidement."
    result = clean_text(text)

    assert result == text


def test_clean_removes_null_characters():
    text = "Bonjour\x00 le monde."
    result = clean_text(text)

    assert result == "Bonjour le monde."

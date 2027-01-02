from src.preprocessing.sentence_splitter import split_sentences
from src.summarization.extractive import lead3_summarize

TEXT = (
    "La gestion de l’eau\n\n"
    "Introduction\n\n"
    "L’eau est essentielle. Les villes en ont besoin.\n\n"
    "Conclusion\n\n"
    "La coopération est indispensable."
)


def test_headings_are_not_sentences():
    sentences = split_sentences(TEXT)

    assert len(sentences) == 3
    assert not any("Introduction" in s or "Conclusion" in s for s in sentences)


def test_lead3_starts_with_real_content():
    summary = lead3_summarize(TEXT)

    assert summary.startswith("L’eau est essentielle.")
    assert "Introduction" not in summary


def test_text_without_blank_lines_still_works():
    sentences = split_sentences("Première phrase. Deuxième phrase.")

    assert sentences == ["Première phrase.", "Deuxième phrase."]
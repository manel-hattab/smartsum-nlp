import pytest

from src import abstractive
from src.evaluation import confidence_interval, rouge
from src.extractive import lead, textrank, tfidf

SENTENCES = [
    "Les abeilles vivent dans une ruche.",
    "Il fait beau aujourd'hui.",
    "Les abeilles fabriquent du miel dans la ruche.",
    "Le miel des abeilles est stocké dans la ruche.",
    "Mon voisin aime la musique.",
]


def test_lead_takes_the_first_sentences():
    assert lead(SENTENCES, 2) == " ".join(SENTENCES[:2])


def test_textrank_prefers_central_sentences():
    summary = textrank(SENTENCES, 2)
    assert "abeilles" in summary
    assert "musique" not in summary


@pytest.mark.parametrize("method", [lead, tfidf, textrank])
def test_extractive_methods_keep_original_sentences_in_order(method):
    summary = method(SENTENCES, 3)
    chosen = [s for s in SENTENCES if s in summary]
    assert len(chosen) == 3
    assert summary == " ".join(chosen)


@pytest.mark.parametrize("method", [lead, tfidf, textrank])
def test_extractive_methods_accept_empty_or_short_texts(method):
    assert method([], 3) == ""
    assert method(["Une phrase."], 3) == "Une phrase."
    assert method(["?", "!", "...", ";"], 2) == "? !"


def test_split_in_parts_keeps_every_sentence():
    parts = abstractive.split_in_parts(["a", "b", "c", "d"], [10, 10, 10, 10], 2)
    assert parts == ["a b", "c d"]


class FakeTokenizer:
    """Un mot = 50 tokens, pour simuler un document long."""

    def encode(self, text, add_special_tokens=False):
        return [0] * 50 * len(text.split())


@pytest.fixture
def parts_read(monkeypatch):
    """Remplace BARThez par une fausse version qui note ce qu'elle lit."""
    read = []
    monkeypatch.setattr(abstractive, "load_model", lambda: (FakeTokenizer(), None))
    monkeypatch.setattr(abstractive, "summarize_part", lambda text: read.append(text) or "résumé")
    return read


def test_barthez_gives_one_summary_per_part(parts_read):
    assert abstractive.barthez(SENTENCES, 3) == "résumé\n\nrésumé\n\nrésumé"


def test_barthez_never_reads_more_than_its_limit(parts_read):
    abstractive.barthez(SENTENCES * 40, 3)
    total = sum(50 * len(part.split()) for part in parts_read)
    assert len(parts_read) == 3
    assert total <= 3 * abstractive.MAX_TOKENS


def test_barthez_on_empty_text():
    assert abstractive.barthez([], 3) == ""


def test_rouge_scores():
    assert rouge("le chat dort", "le chat dort")["rouge1"] == 1
    assert rouge("le chat dort", "une voiture rouge")["rouge1"] == 0
    assert rouge("été", "ete")["rouge1"] == 0  # les accents comptent


def test_confidence_interval_contains_the_mean():
    low, high = confidence_interval([0.1, 0.2, 0.3, 0.4])
    assert low < 0.25 < high

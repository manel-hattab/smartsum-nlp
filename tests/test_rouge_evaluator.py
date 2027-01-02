import pytest

from src.evaluation.rouge_evaluator import FrenchTokenizer, calculate_rouge


def test_accents_are_kept():
    tokens = FrenchTokenizer().tokenize("L'été des élèves")
    assert tokens == ["l", "été", "des", "élèves"]


def test_no_common_word_gives_zero():
    scores = calculate_rouge("été élève éducation", "ému ôté épée")
    assert scores["rouge1"] == 0.0


def test_identical_text_gives_one():
    scores = calculate_rouge("les élèves étudient", "les élèves étudient")
    assert scores["rouge1"] == pytest.approx(1.0)
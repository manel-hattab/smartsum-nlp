import pytest

from src.qa import DocumentQA, coverage, is_yes_no, sentence_at

SENTENCES = [
    "Le chat de Marie s'appelle Félix.",
    "Félix mange des croquettes.",
    "La maison possède un grand jardin.",
    "Le jardin contient trois pommiers.",
    "Marie travaille dans une école.",
]


def fake_reader(answer, score):
    """Remplace CamemBERT : renvoie toujours la même réponse."""
    def read(question, context, max_answer_len):
        start = max(0, context.find(answer))
        return {"answer": answer, "score": score, "start": start, "end": start + len(answer)}
    return read


def test_search_finds_the_right_passage():
    best = DocumentQA(SENTENCES).search("Combien de pommiers contient le jardin ?")[0]
    assert "trois pommiers" in best["text"]


def test_answer_with_its_source_sentence():
    qa = DocumentQA(SENTENCES, fake_reader("trois pommiers", 0.9))
    result = qa.ask("Que contient le jardin ?")
    assert result["status"] == "found"
    assert result["answer"] == "trois pommiers"
    assert result["source"] == "Le jardin contient trois pommiers."


def test_question_outside_the_document_is_absent():
    result = DocumentQA(SENTENCES, fake_reader("Félix", 0.99)).ask("Quelle est la capitale de la France ?")
    assert result["status"] == "absent"
    assert result["answer"] is None


def test_same_word_is_recognized_in_question_and_text():
    """spaCy donne « carbon » dans la question et « carbone » dans le texte."""
    question = "Quand faut-il atteindre la neutralité carbone ?"
    text = "L'agence veut atteindre la neutralité carbone en 2050."
    assert coverage(question, text) == 0.75  # il ne manque que « faut »


def test_low_confidence_is_absent():
    result = DocumentQA(SENTENCES, fake_reader("trois", 0.1)).ask("Que contient le jardin ?")
    assert result["status"] == "absent"


def test_yes_no_question_shows_the_closest_passage():
    result = DocumentQA(SENTENCES, fake_reader("x", 0.9)).ask("Marie travaille-t-elle dans une école ?")
    assert result["status"] == "yes_no"
    assert "Marie travaille dans une école." in result["source"]


@pytest.mark.parametrize("question, expected", [
    ("Les abeilles piquent-elles ?", True),
    ("Est-ce que la reine pond ?", True),
    ("Où vivent-elles ?", False),
    ("Combien d'yeux a-t-elle ?", False),
    ("Qu'est-ce que le nectar ?", False),
])
def test_is_yes_no(question, expected):
    assert is_yes_no(question) is expected


def test_sentence_at():
    assert sentence_at(["Abc.", "Def."], 1) == "Abc."
    assert sentence_at(["Abc.", "Def."], 6) == "Def."

from src.qa.rag_pipeline import RAGPipeline

TEXT = (
    "Après utilisation, les eaux usées sont collectées et acheminées vers des stations "
    "d’épuration. Selon leur qualité, certaines eaux traitées peuvent être réutilisées "
    "pour l’irrigation des espaces verts."
)


def test_yes_no_questions_are_detected():
    assert RAGPipeline.is_yes_no_question("Les eaux traitées peuvent-elles être réutilisées ?")
    assert RAGPipeline.is_yes_no_question("Peut-on réutiliser les eaux usées ?")
    assert RAGPipeline.is_yes_no_question("Est-ce que les fuites coûtent cher ?")


def test_open_questions_are_not_yes_no():
    assert not RAGPipeline.is_yes_no_question("Quelles sont les causes des fuites ?")
    assert not RAGPipeline.is_yes_no_question("Combien de collaborateurs a-t-elle ?")
    assert not RAGPipeline.is_yes_no_question("Qu'est-ce que l'ADEME ?")


def test_best_sentence_picks_the_relevant_one():
    sentence = RAGPipeline.best_sentence(
        "Les eaux usées traitées peuvent-elles être réutilisées ?", [TEXT]
    )

    assert sentence is not None
    assert "irrigation" in sentence


def test_clean_answer_removes_spaces_and_commas():
    assert RAGPipeline._clean_answer(" changement climatique, ") == "changement climatique"


def test_sentence_around_returns_the_source_sentence():
    start = TEXT.find("irrigation")
    end = start + len("irrigation")

    assert RAGPipeline._sentence_around(TEXT, start, end).startswith("Selon leur qualité")
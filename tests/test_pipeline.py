
from src.preprocessing.pipeline import preprocess_document


def test_preprocess_txt(tmp_path):
    file_path = tmp_path / "course.txt"

    file_path.write_text(
        "Le NLP est intéressant. "
        "Il permet aux machines de comprendre le langage humain. "
        "Il possède plusieurs applications.",
        encoding="utf-8"
    )

    result = preprocess_document(str(file_path))

    assert result["text"] != ""
    assert len(result["sentences"]) == 3
    assert result["num_sentences"] == 3


from pathlib import Path
import pytest

from src.preprocessing.document_loader import load_document


def test_load_txt(tmp_path):
    file_path = tmp_path / "test.txt"
    content = "Le traitement automatique du langage naturel."
    file_path.write_text(content, encoding="utf-8")

    result = load_document(str(file_path))

    assert result == content


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_document("fichier_inexistant.txt")


def test_unsupported_format(tmp_path):
    file_path = tmp_path / "test.docx"
    file_path.write_text("Contenu", encoding="utf-8")

    with pytest.raises(ValueError):
        load_document(str(file_path))


def test_empty_txt(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        load_document(str(file_path))

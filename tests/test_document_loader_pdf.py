
import fitz
from src.preprocessing.document_loader import load_document


def test_load_pdf(tmp_path):
    file_path = tmp_path / "test.pdf"

    # Création d'un PDF de test
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (50, 50),
        "Le traitement automatique du langage naturel."
    )
    doc.save(file_path)
    doc.close()

    # Extraction du texte
    result = load_document(str(file_path))

    assert "traitement automatique" in result
    assert result.strip() != ""

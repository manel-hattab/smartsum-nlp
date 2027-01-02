from pathlib import Path

import fitz
import pytest

from src.preprocessing import clean_text, keywords, load_document, split_sentences


def make_pdf(pages):
    """Crée un petit PDF avec un pied de page sur chaque page."""
    pdf = fitz.open()
    for number, text in enumerate(pages, 1):
        page = pdf.new_page()
        page.insert_text((72, 100), text)
        page.insert_text((72, 800), f"Page {number}")
    return pdf.tobytes()


def test_accents_and_apostrophes_are_kept():
    assert clean_text("L'été,  la  forêt\u00a0!") == "L'été, la forêt !"


def test_words_cut_at_line_end_are_joined():
    assert clean_text("une informa-\ntion utile") == "une information utile"


def test_simple_line_break_becomes_a_space_and_blank_line_is_kept():
    assert clean_text("a\nb\n\n\nc") == "a b\n\nc"


def test_sentences_are_split_and_headings_ignored():
    text = "Chapitre 1 : La ruche\n\nLe chat dort. Le chien mange."
    assert split_sentences(text) == ["Le chat dort.", "Le chien mange."]


def test_text_with_only_short_lines_is_not_lost():
    assert split_sentences("Liste de courses") == ["Liste de courses"]


def test_keywords_use_base_form_without_accents():
    assert keywords("Les abeilles fabriquent du miel") == ("abeille", "fabriquer", "miel")


def test_txt_in_utf8_and_windows_encoding():
    text = "L'été est arrivé à la ruche."
    for encoding in ("utf-8", "utf-8-sig", "cp1252"):
        assert load_document("cours.txt", text.encode(encoding))["text"] == text


def test_pdf_footer_is_removed():
    data = make_pdf(["Le chat dort.", "Le chien mange.", "La souris court."])
    assert load_document("cours.pdf", data)["sentences"] == [
        "Le chat dort.", "Le chien mange.", "La souris court.",
    ]


def test_pdf_lines_of_a_paragraph_are_joined():
    """Une ligne qui commence par une majuscule ne coupe pas le paragraphe."""
    pdf = fitz.open()
    page = pdf.new_page()
    lines = ["Titre", "Cet insecte est arrivé en", "France en 2004. Il chasse les", "abeilles.", "Autre paragraphe ici."]
    for text, y in zip(lines, [60, 100, 114, 128, 160]):
        page.insert_text((72, y), text, fontsize=18 if text == "Titre" else 11)
    assert load_document("cours.pdf", pdf.tobytes())["sentences"] == [
        "Cet insecte est arrivé en France en 2004.", "Il chasse les abeilles.", "Autre paragraphe ici.",
    ]


def test_example_pdf_and_txt_give_the_same_sentences():
    folder = Path(__file__).parents[1] / "data" / "corpus"
    pdf, txt = (load_document(f"abeilles.{ext}", (folder / f"abeilles.{ext}").read_bytes()) for ext in ("pdf", "txt"))
    assert pdf["sentences"] == txt["sentences"]


def test_unreadable_documents_give_a_clear_error():
    scanned = fitz.open()
    scanned.new_page()  # page sans texte, comme un PDF scanné
    for name, data in [("vide.txt", b""), ("image.png", b"abc"), ("scan.pdf", scanned.tobytes())]:
        with pytest.raises(ValueError):
            load_document(name, data)


from src.preprocessing.document_loader import load_document
from src.preprocessing.text_cleaner import clean_text
from src.preprocessing.sentence_splitter import split_sentences


def preprocess_document(file_path: str) -> dict:
    """
    Exécute le pipeline complet de prétraitement.

    Returns:
        Un dictionnaire contenant le texte nettoyé
        et la liste des phrases.
    """

    # 1. Extraction
    raw_text = load_document(file_path)

    # 2. Nettoyage
    cleaned_text = clean_text(raw_text)

    # 3. Segmentation
    sentences = split_sentences(cleaned_text)

    if not sentences:
        raise ValueError("Aucune phrase détectée dans le document.")

    return {
        "text": cleaned_text,
        "sentences": sentences,
        "num_sentences": len(sentences)
    }

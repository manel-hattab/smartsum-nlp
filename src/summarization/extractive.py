
import spacy


# Chargement du modèle français spaCy
nlp = spacy.load("fr_core_news_md")


def lead3_summarize(text: str) -> str:
    """
    Génère un résumé extractif en sélectionnant
    les trois premières phrases du texte.

    Args:
        text: Texte original en français.

    Returns:
        Résumé composé des trois premières phrases.
    """

    if not text or not text.strip():
        return ""

    doc = nlp(text)

    sentences = [
        sentence.text.strip()
        for sentence in doc.sents
        if sentence.text.strip()
    ]

    summary = " ".join(sentences[:3])

    return summary

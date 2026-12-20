
import spacy

# Chargement du modèle français
nlp = spacy.load("fr_core_news_md")


def split_sentences(text: str) -> list[str]:
    """
    Découpe un texte français en phrases avec spaCy.
    Fusionne certains fragments manifestement incomplets.
    """

    if not text or not text.strip():
        return []

    doc = nlp(text)

    sentences = [
        sentence.text.strip()
        for sentence in doc.sents
        if sentence.text.strip()
    ]

    # Fragments qui ne constituent généralement pas
    # une phrase complète lorsqu'ils sont isolés.
    incomplete_endings = {
        "ce", "cet", "cette", "ces",
        "le", "la", "les", "un", "une", "des",
        "du", "de", "à", "au", "aux",
        "dans", "sur", "avec", "pour", "par",
        "et", "ou", "mais", "car",
        "qui", "que", "dont", "où",
    }

    merged_sentences = []

    for sentence in sentences:
        words = sentence.split()

        if not words:
            continue

        last_word = words[-1].lower().strip(".,;:!?")

        if (
            merged_sentences
            and len(words) <= 2
            and last_word in incomplete_endings
        ):
            merged_sentences[-1] += " " + sentence
        else:
            merged_sentences.append(sentence)

    return merged_sentences

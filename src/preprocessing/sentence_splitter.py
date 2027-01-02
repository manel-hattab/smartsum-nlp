import re

import spacy

# Chargement du modèle français
nlp = spacy.load("fr_core_news_md")

# Un titre est un bloc court qui ne se termine pas par une ponctuation de phrase.
_SENTENCE_END = (".", "!", "?", ":", ";", "…", "»")
_MAX_HEADING_WORDS = 12


def _is_heading(block: str) -> bool:
    """Indique si un bloc de texte ressemble à un titre de section."""
    words = block.split()

    if not words or len(words) > _MAX_HEADING_WORDS:
        return False

    return not block.rstrip().endswith(_SENTENCE_END)


def split_sentences(text: str) -> list[str]:
    """
    Découpe un texte français en phrases avec spaCy.

    - Le texte est d'abord découpé en paragraphes (lignes vides).
    - Les titres de sections (blocs courts sans ponctuation finale)
      ne sont pas des phrases : ils sont ignorés.
    - Fusionne certains fragments manifestement incomplets.
    """

    if not text or not text.strip():
        return []

    sentences = []

    for block in re.split(r"\n\s*\n", text):
        # Les retours à la ligne internes d'un paragraphe deviennent des espaces
        block = re.sub(r"\s*\n\s*", " ", block).strip()

        if not block or _is_heading(block):
            continue

        doc = nlp(block)

        sentences.extend(
            sentence.text.strip()
            for sentence in doc.sents
            if sentence.text.strip()
        )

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
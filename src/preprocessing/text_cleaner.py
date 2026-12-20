
import re


def clean_text(text: str) -> str:
    """
    Nettoie un texte extrait d'un document PDF ou TXT.

    - Supprime les caractères invisibles inutiles.
    - Normalise les espaces.
    - Supprime les numéros de pages isolés.
    - Réduit les sauts de ligne excessifs.
    - Préserve les accents et la ponctuation française.
    """

    if not text or not text.strip():
        return ""

    # Normaliser les retours à la ligne
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Supprimer les caractères nuls
    text = text.replace("\x00", "")

    # Supprimer les caractères invisibles courants
    text = text.replace("\ufeff", "").replace("\u200b", "")

    # Normaliser les espaces et tabulations
    text = re.sub(r"[ \t]+", " ", text)

    # Nettoyer les espaces autour des sauts de ligne
    text = re.sub(r" *\n *", "\n", text)

    # Supprimer les numéros de page isolés
    text = re.sub(r"(?m)^\s*\d{1,3}\s*$", "", text)

    # Réduire les sauts de ligne excessifs
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

"""
Étape 1 : lire un document (PDF ou TXT), nettoyer le texte
et le découper en phrases.
"""

import re
import unicodedata
from collections import Counter
from functools import lru_cache
from statistics import median

import fitz  # PyMuPDF
import spacy

nlp = spacy.load("fr_core_news_md")

SENTENCE_END = (".", "!", "?", ":", ";", "…", "»")


# ---------- Lecture du fichier ----------

def read_txt(data: bytes) -> str:
    """Lit un fichier texte en UTF-8 ou, à défaut, en encodage Windows (ANSI)."""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def read_lines(page) -> list[dict]:
    """Renvoie les lignes d'une page avec leur position et la taille des lettres."""
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(span["text"] for span in line["spans"]).strip()
            if text:
                _, top, _, bottom = line["bbox"]
                size = round(line["spans"][0]["size"])
                lines.append({"text": text, "top": top, "bottom": bottom, "size": size})
    return lines


def read_pdf(data: bytes) -> str:
    """Extrait les paragraphes d'un PDF, sans les en-têtes ni les pieds de page."""
    with fitz.open(stream=data, filetype="pdf") as pdf:
        pages = [read_lines(page) for page in pdf]

    # Une ligne répétée sur plus de la moitié des pages est un en-tête ou un pied
    # de page. Les chiffres sont masqués : « Page 1 » et « Page 2 » se valent.
    def mask(line):
        return re.sub(r"\d+", "#", line["text"])

    counts = Counter(text for lines in pages for text in {mask(line) for line in lines})
    limit = max(3, len(pages) * 0.6)

    paragraphs, previous = [], None
    for lines in pages:
        lines = [line for line in lines if counts[mask(line)] < limit]
        gaps = [b["top"] - a["bottom"] for a, b in zip(lines, lines[1:])]
        normal_gap = median(gaps) if gaps else 0

        for i, line in enumerate(lines):
            height = line["bottom"] - line["top"]
            if previous is None or line["size"] != previous["size"]:
                same_paragraph = False  # début du texte ou changement titre / texte
            elif i == 0 or gaps[i - 1] < -2 * height:
                # Nouvelle page ou colonne : la phrase en cours continue-t-elle ?
                same_paragraph = not previous["text"].endswith(SENTENCE_END)
            else:
                same_paragraph = gaps[i - 1] <= normal_gap + 0.25 * height

            if same_paragraph:
                paragraphs[-1] += "\n" + line["text"]
            else:
                paragraphs.append(line["text"])
            previous = line

    return "\n\n".join(paragraphs)


# ---------- Nettoyage ----------

def clean_text(text: str) -> str:
    """Nettoie le texte. Les accents, majuscules et ponctuations sont conservés."""
    text = unicodedata.normalize("NFKC", text)              # ligatures, espaces spéciaux
    text = re.sub(r"[\u200b\ufeff\x00\u00ad]", "", text)     # caractères invisibles
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?<=[a-zà-ÿ])-\n(?=[a-zà-ÿ])", "", text)  # mots coupés en fin de ligne
    text = re.sub(r"[ \t]*\n[ \t]*", "\n", text)
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)            # retour à la ligne simple
    text = re.sub(r"\n{2,}", "\n\n", text)                  # une ligne vide = un paragraphe
    return re.sub(r"[ \t]+", " ", text).strip()


# ---------- Découpage en phrases ----------

def is_heading(paragraph: str) -> bool:
    """Un titre est un paragraphe court, sans ponctuation finale."""
    return len(paragraph.split()) <= 12 and not paragraph.endswith(SENTENCE_END)


def split_sentences(text: str) -> list[str]:
    """Découpe le texte en phrases avec spaCy. Les titres sont ignorés."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    body = [p for p in paragraphs if not is_heading(p)] or paragraphs

    return [
        sentence.text.strip()
        for doc in nlp.pipe(body)
        for sentence in doc.sents
        if sentence.text.strip()
    ]


# ---------- Mots-clés (utilisés par TF-IDF, TextRank et le chat) ----------

@lru_cache(maxsize=20000)
def keywords(text: str) -> tuple[str, ...]:
    """
    Garde les mots porteurs de sens, sous leur forme de base et sans accents :
    « Les abeilles fabriquent du miel » -> abeille, fabriquer, miel
    """
    words = []
    for token in nlp(text):
        if token.pos_ in {"NOUN", "PROPN", "VERB", "ADJ", "NUM"} and not token.is_stop:
            word = unicodedata.normalize("NFD", token.lemma_.lower())
            word = "".join(c for c in word if unicodedata.category(c) != "Mn")
            if len(word) > 1:
                words.append(word)
    return tuple(words)


# ---------- Fonction principale ----------

def load_document(name: str, data: bytes) -> dict:
    """Renvoie le texte nettoyé et les phrases d'un fichier PDF ou TXT."""
    extension = name.lower().rsplit(".", 1)[-1]

    if extension == "pdf":
        text = clean_text(read_pdf(data))
    elif extension == "txt":
        text = clean_text(read_txt(data))
    else:
        raise ValueError("Format non accepté : utilisez un fichier PDF ou TXT.")

    if not text:
        raise ValueError(
            "Aucun texte trouvé. Le fichier est vide ou c'est un PDF scanné (image)."
        )

    return {"text": text, "sentences": split_sentences(text)}

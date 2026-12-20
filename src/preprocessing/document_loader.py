
from pathlib import Path
from collections import Counter
import re
import fitz  # PyMuPDF


def _normalize_line(line: str) -> str:
    """Normalise une ligne pour comparer les en-têtes."""
    return re.sub(r"\s+", " ", line).strip().lower()


def _remove_repeated_lines(pages: list[str]) -> list[str]:
    """
    Supprime les lignes courtes qui se répètent sur au moins
    60 % des pages du PDF.

    Les lignes contenant uniquement des nombres sont également
    ignorées ici : elles seront traitées par le nettoyage.
    """
    if len(pages) < 3:
        return pages

    page_lines = []

    for page in pages:
        lines = [
            line.strip()
            for line in page.splitlines()
            if line.strip()
        ]
        page_lines.append(lines)

    counts = Counter()

    for lines in page_lines:
        # Une ligne est comptée une seule fois par page.
        unique_lines = {
            _normalize_line(line)
            for line in lines
            if len(line.strip()) <= 60
            and not line.strip().isdigit()
        }
        counts.update(unique_lines)

    threshold = max(3, int(len(pages) * 0.6))

    repeated_lines = {
        line
        for line, count in counts.items()
        if count >= threshold
    }

    cleaned_pages = []

    for lines in page_lines:
        cleaned_lines = [
            line
            for line in lines
            if _normalize_line(line) not in repeated_lines
        ]
        cleaned_pages.append("\n".join(cleaned_lines))

    return cleaned_pages


def load_document(file_path: str) -> str:
    """
    Charge un document PDF ou TXT et extrait son texte.

    Les lignes répétées sur plusieurs pages PDF sont supprimées.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        with fitz.open(path) as pdf:
            pages = [page.get_text() for page in pdf]

        pages = _remove_repeated_lines(pages)
        text = "\n".join(pages)

    elif extension == ".txt":
        text = path.read_text(encoding="utf-8")

    else:
        raise ValueError(
            "Format non supporté. Utilisez un fichier PDF ou TXT."
        )

    if not text.strip():
        raise ValueError("Aucun texte n'a été extrait du document.")

    return text

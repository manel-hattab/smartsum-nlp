
from pathlib import Path
from collections import Counter
from io import BytesIO
import re
import shutil

import fitz
import pytesseract
from PIL import Image


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def _normalize_line(line: str) -> str:
    """Normalize a line for repeated header/footer detection."""
    return re.sub(r"\s+", " ", line).strip().lower()


def _clean_extracted_text(text: str) -> str:
    """
    Conservative cleaning of extracted French text.

    Avoids aggressive transformations that could damage
    correctly extracted French words.
    """

    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ")
    text = text.replace("\u202f", " ")

    # Join words split by a hyphen at the end of a line.
    text = re.sub(
        r"(?<=[a-zàâäéèêëïîôöùûüÿç])[-‐‑]\s*\n\s*(?=[a-zàâäéèêëïîôöùûüÿç])",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Fix known OCR errors from the tested ADEME document.
    corrections = {
        "respec tueux": "respectueux",
        "prospec tive": "prospective",
        "prospecti ve": "prospective",
        "collective ment": "collectivement",
        "euro - péenne": "européenne",
        "euro - peenne": "europeenne",
        "euro -": "euro-",

        "del’environnement": "de l’environnement",
        "maisaussi": "mais aussi",
        "dansdes": "dans des",
        "auxcitoyens": "aux citoyens",
        "etharmonieuse": "et harmonieuse",
        "ensembledes": "ensemble des",
        "detous": "de tous",
        "entreses": "entre ses",
        "depublications": "de publications",
        "projetsoutenus": "projets soutenus",
        "dansle": "dans le",
        "Sonaction": "Son action",
        "Agence dela": "Agence de la",
        "2020dans": "2020 dans",

        # Known errors from Plycopie.pdf
        "opportunitéde": "opportunité de",
        "mondede": "monde de",
        "rechercheuniversitaire": "recherche universitaire",
        "initierles": "initier les",
        "03heures": "03 heures",
        "04heures": "04 heures",
        "05heures": "05 heures",
        "lapersonnalité": "la personnalité",
        "larecherche": "la recherche",
        "variésdans": "variés dans",
    }

    for incorrect, correct in corrections.items():
        text = re.sub(
            re.escape(incorrect),
            correct,
            text,
            flags=re.IGNORECASE
        )

    # Normalize spaces before punctuation.
    # French typography convention: space before ; : ! ?
    # Do not modify spaces inside words.
    text = re.sub(r"[ \t]*([;:!?])", r" \1", text)

    # Remove spaces before commas and periods.
    text = re.sub(r"[ \t]+([,.])", r"\1", text)

    # Ensure one space after punctuation when followed by a letter.
    text = re.sub(
        r"([,;:!?])(?=[A-Za-zÀ-ÿ])",
        r"\1 ",
        text
    )

    # Normalize spaces without joining paragraphs.
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(lines)

    # Preserve paragraph breaks.
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Convert single line breaks into spaces.
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)

    # Collapse repeated spaces.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)

    return text.strip()


# ============================================================
# REMOVE REPEATED HEADERS AND FOOTERS
# ============================================================

def _remove_repeated_lines(pages: list[str]) -> list[str]:
    """Remove short lines repeated across multiple PDF pages."""

    if len(pages) < 3:
        return pages

    page_lines = [
        [line.strip() for line in page.splitlines() if line.strip()]
        for page in pages
    ]

    counts = Counter()

    for lines in page_lines:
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


# ============================================================
# TESSERACT CONFIGURATION
# ============================================================

def _configure_tesseract():
    """Configure Tesseract and verify French language data."""

    windows_tesseract = Path(
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    if not shutil.which("tesseract") and windows_tesseract.exists():
        pytesseract.pytesseract.tesseract_cmd = str(windows_tesseract)

    project_root = Path(__file__).resolve().parents[2]
    tessdata_dir = project_root / "models" / "tessdata"
    french_data = tessdata_dir / "fra.traineddata"

    if not french_data.exists():
        raise FileNotFoundError(
            f"French OCR data not found: {french_data}"
        )

    return tessdata_dir


# ============================================================
# OCR PDF PAGE
# ============================================================

def _ocr_pdf_page(page, tessdata_dir: Path) -> str:
    """Perform French OCR on a PDF page."""

    pix = page.get_pixmap(
        matrix=fitz.Matrix(2, 2),
        alpha=False
    )

    image = Image.open(BytesIO(pix.tobytes("png")))

    config = f"--tessdata-dir {tessdata_dir} --psm 3"

    return pytesseract.image_to_string(
        image,
        lang="fra",
        config=config
    )


# ============================================================
# LOAD DOCUMENT
# ============================================================

def load_document(file_path: str) -> str:
    """
    Load a PDF or TXT document.

    PDF:
    - Native PyMuPDF extraction.
    - French OCR fallback for pages with insufficient text.
    - Repeated header/footer removal.
    - Conservative text cleaning.

    TXT:
    - UTF-8 reading.
    - Conservative text cleaning.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":

        with fitz.open(path) as pdf:
            pages = []

            for page_number, page in enumerate(pdf, start=1):

                # Prefer native extraction.
                page_text = page.get_text().strip()

                # OCR only when native extraction is insufficient.
                if len(page_text) < 30:

                    print(
                        f"OCR en cours : page "
                        f"{page_number}/{len(pdf)}...",
                        flush=True
                    )

                    tessdata_dir = _configure_tesseract()
                    page_text = _ocr_pdf_page(page, tessdata_dir)

                pages.append(page_text)

        pages = _remove_repeated_lines(pages)

        cleaned_pages = [
            _clean_extracted_text(page)
            for page in pages
        ]

        text = "\n\n".join(
            page for page in cleaned_pages if page
        )

    elif extension == ".txt":

        text = path.read_text(encoding="utf-8")
        text = _clean_extracted_text(text)

    else:
        raise ValueError(
            "Unsupported format. Use PDF or TXT."
        )

    if not text.strip():
        raise ValueError(
            "No text could be extracted from the document."
        )

    return text

"""
Étape 4 : avis des utilisateurs.
Après chaque résumé, l'utilisateur donne trois notes de 1 à 5.
Les avis sont ajoutés dans results/avis_utilisateurs.csv.
"""

import csv
from datetime import datetime
from pathlib import Path

RATINGS_FILE = Path(__file__).resolve().parents[1] / "results" / "avis_utilisateurs.csv"

CRITERIA = {
    "fidélité": "Est-ce que tout est vrai ?",
    "couverture": "Les idées importantes sont-elles là ?",
    "lisibilité": "Est-ce clair et bien écrit ?",
}
COLUMNS = ["date", "document", "méthode", "longueur", *CRITERIA]


def save_rating(document: str, method: str, length: int, notes: dict):
    """Ajoute un avis à la fin du fichier (créé au premier avis)."""
    RATINGS_FILE.parent.mkdir(exist_ok=True)
    is_new = not RATINGS_FILE.exists()
    with open(RATINGS_FILE, "a", encoding="utf-8-sig" if is_new else "utf-8", newline="") as file:
        writer = csv.DictWriter(file, COLUMNS, delimiter=";")
        if is_new:
            writer.writeheader()
        date = datetime.now().strftime("%Y-%m-%d %H:%M")
        writer.writerow({"date": date, "document": document, "méthode": method, "longueur": length, **notes})


def average_ratings() -> list[dict]:
    """Calcule la moyenne des notes de chaque méthode."""
    if not RATINGS_FILE.exists():
        return []
    with open(RATINGS_FILE, encoding="utf-8-sig", newline="") as file:
        ratings = list(csv.DictReader(file, delimiter=";"))

    table = []
    for method in sorted({r["méthode"] for r in ratings}):
        rows = [r for r in ratings if r["méthode"] == method]
        means = {c: f"{sum(int(r[c]) for r in rows) / len(rows):.1f}" for c in CRITERIA}
        table.append({"méthode": method, "nombre d'avis": len(rows), **means})
    return table

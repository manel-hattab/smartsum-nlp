"""
Évalue le chat sur le corpus des abeilles.

    python scripts/evaluate_qa.py            -> 30 questions de test
    python scripts/evaluate_qa.py reglage    -> 20 questions de réglage
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from src.preprocessing import load_document
from src.qa import DocumentQA

CORPUS = ROOT / "data" / "corpus"


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).lower()


def is_correct(result: dict, expected: list[str]) -> bool:
    """Réponse attendue vide = le système doit dire que l'information est absente."""
    if not expected:
        return result["status"] == "absent"
    return result["answer"] is not None and any(
        normalize(e) in normalize(result["answer"]) for e in expected
    )


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "test"
    questions = json.loads((CORPUS / "questions.json").read_text(encoding="utf-8"))[part]
    pdf = CORPUS / "abeilles.pdf"
    qa = DocumentQA(load_document(pdf.name, pdf.read_bytes())["sentences"])

    details = []
    for item in questions:
        result = qa.ask(item["question"])
        correct = is_correct(result, item["reponses"])
        details.append({**item, "obtenu": result["answer"], "correct": correct})
        print("OK    " if correct else "ERREUR", item["question"], "->", result["answer"] or "absent")

    present = [d["correct"] for d in details if d["reponses"]]
    absent = [d["correct"] for d in details if not d["reponses"]]
    print(f"\nRéponse présente dans le document : {sum(present)}/{len(present)} bonnes réponses")
    print(f"Réponse absente du document       : {sum(absent)}/{len(absent)} absences détectées")

    output = {
        "partie": part,
        "bonnes_reponses": f"{sum(present)}/{len(present)}",
        "absences_detectees": f"{sum(absent)}/{len(absent)}",
        "details": details,
    }
    path = ROOT / "results" / f"qa_{part}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

"""
Compare les 4 méthodes de résumé avec ROUGE.

    python scripts/evaluate_summaries.py            -> 8 chapitres du cours sur les abeilles
    python scripts/evaluate_summaries.py xlsum      -> 100 articles de presse (XL-Sum)
    python scripts/evaluate_summaries.py xlsum 20   -> 20 articles (plus rapide)
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")

from src.abstractive import barthez
from src.evaluation import confidence_interval, rouge
from src.extractive import lead, textrank, tfidf
from src.preprocessing import clean_text, split_sentences

CORPUS = ROOT / "data" / "corpus"
RESULTS = ROOT / "results"
SEED = 42

# Méthode et longueur (nombre de phrases, ou de parties pour BARThez).
# Longueurs choisies sur les données de validation de XL-Sum, jamais sur le test.
METHODS = {"Lead": (lead, 2), "TF-IDF": (tfidf, 2), "TextRank": (textrank, 2), "BARThez": (barthez, 1)}


def load_bees() -> list[tuple[str, str]]:
    """Les 8 chapitres du cours et leurs résumés de référence."""
    text = (CORPUS / "abeilles.txt").read_text(encoding="utf-8")
    chapters = re.split(r"\n\n(?=Chapitre \d)", text)[1:]
    references = json.loads((CORPUS / "resumes.json").read_text(encoding="utf-8"))
    return [(chapter, r["resume"]) for chapter, r in zip(chapters, references)]


def load_xlsum(count: int) -> list[tuple[str, str]]:
    """Articles de BBC Afrique tirés au hasard dans la partie test de XL-Sum."""
    from datasets import load_dataset

    data = load_dataset("csebuetnlp/xlsum", "french", split="test", trust_remote_code=True)
    return [(a["text"], a["summary"]) for a in data.shuffle(seed=SEED).select(range(count))]


def main():
    corpus = sys.argv[1] if len(sys.argv) > 1 else "abeilles"
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    documents = load_xlsum(count) if corpus == "xlsum" else load_bees()
    RESULTS.mkdir(exist_ok=True)

    details = []
    for i, (text, reference) in enumerate(documents, 1):
        sentences = split_sentences(clean_text(text))
        row = {"document": i, "reference": reference}
        for name, (method, n) in METHODS.items():
            summary = method(sentences, n)
            row[name] = {"resume": summary, **rouge(summary, reference)}
        details.append(row)
        print(f"{i}/{len(documents)}", end="\r")

    scores = {}
    print(f"{'Méthode':10} ROUGE-1  ROUGE-2  ROUGE-L   écart ROUGE-1 avec Lead (intervalle 95 %)")
    for name in METHODS:
        scores[name] = {m: sum(d[name][m] for d in details) / len(details) for m in ("rouge1", "rouge2", "rougeL")}
        gaps = [d[name]["rouge1"] - d["Lead"]["rouge1"] for d in details]
        low, high = confidence_interval(gaps)
        scores[name]["ecart_lead_rouge1"] = [sum(gaps) / len(gaps), low, high]
        print(f"{name:10} {scores[name]['rouge1']:.3f}    {scores[name]['rouge2']:.3f}    {scores[name]['rougeL']:.3f}"
              f"     {sum(gaps) / len(gaps):+.3f} [{low:+.3f} ; {high:+.3f}]")

    output = {"corpus": corpus, "documents": len(documents), "scores": scores, "details": details}
    (RESULTS / f"resumes_{corpus}.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

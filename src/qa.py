"""
Étape 3 : répondre aux questions sur le document.
1. Recherche : TF-IDF trouve les passages proches de la question.
2. Lecture   : CamemBERT extrait la réponse de ces passages.
3. Contrôle  : si rien n'est assez sûr, on dit que l'information est absente.
"""

import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from transformers import AutoTokenizer, pipeline

from src.preprocessing import keywords

MODEL_NAME = "etalab-ia/camembert-base-squadFR-fquad-piaf"
# Vocabulaire du modèle au format « rapide ». Le format d'origine fait planter
# Python sous Windows quand Streamlit ou scikit-learn sont déjà chargés.
TOKENIZER_DIR = Path(__file__).parent / "camembert_tokenizer"

PASSAGE_SIZE = 3      # phrases par passage
TOP_K = 3             # passages lus pour chaque question
MIN_CONFIDENCE = 0.3  # confiance minimale de CamemBERT
MIN_COVERAGE = 0.5    # le passage doit contenir plus de la moitié des mots-clés
PREFIX = 6            # nombre de lettres comparées entre deux mots


@lru_cache(maxsize=1)
def load_reader():
    """Charge CamemBERT une seule fois (téléchargement au premier lancement)."""
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_DIR)
    return pipeline("question-answering", model=MODEL_NAME, tokenizer=tokenizer, device=-1)


def is_yes_no(question: str) -> bool:
    """Détecte une question fermée, comme « Les abeilles piquent-elles ? »."""
    question = question.lower().replace("’", "'")
    if question.startswith("est-ce qu"):
        return True
    start = " ".join(question.split()[:3])
    if re.search(r"\b(qui|que|qu|quoi|quel\w*|quand|où|comment|pourquoi|combien)\b", start):
        return False
    return bool(re.search(r"-(il|elle|ils|elles|on)\b", question))


def coverage(question: str, text: str) -> float:
    """
    Part des mots-clés de la question que l'on retrouve dans le texte.
    On compare le début des mots, car spaCy donne parfois deux formes de base
    différentes au même mot (« carbone » et « carbon »).
    """
    words = {word[:PREFIX] for word in keywords(question)}
    found = words & {word[:PREFIX] for word in keywords(text)}
    return len(found) / len(words) if words else 0.0


class DocumentQA:
    """Un objet par document : chaque utilisateur a le sien."""

    def __init__(self, sentences: list[str], reader=None):
        self.reader = reader
        self.passages = [
            sentences[i:i + PASSAGE_SIZE]
            for i in range(max(1, len(sentences) - PASSAGE_SIZE + 1))
        ]
        texts = [" ".join(p) for p in self.passages]
        self.vectorizer = TfidfVectorizer(analyzer=keywords, sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(texts)

    def search(self, question: str, top_k: int = TOP_K) -> list[dict]:
        """Renvoie les passages les plus proches de la question."""
        scores = cosine_similarity(self.vectorizer.transform([question]), self.matrix)[0]
        best = np.argsort(-scores, kind="stable")[:top_k]
        return [
            {"sentences": self.passages[i], "text": " ".join(self.passages[i]), "score": float(scores[i])}
            for i in best if scores[i] > 0
        ]

    def ask(self, question: str) -> dict:
        """
        Répond à une question. Le résultat contient :
        - status : "found" (réponse trouvée), "yes_no" (question fermée) ou "absent" ;
        - answer, source (extrait du document), confidence et passages.
        """
        passages = self.search(question)
        result = {"status": "absent", "answer": None, "source": None,
                  "confidence": 0.0, "passages": [p["text"] for p in passages]}

        # Un passage qui ne parle pas du sujet de la question est écarté
        passages = [p for p in passages if coverage(question, p["text"]) > MIN_COVERAGE]
        if not passages:
            return result

        # CamemBERT ne sait pas dire oui ou non : on montre le passage le plus proche
        if is_yes_no(question):
            best = max(passages, key=lambda p: coverage(question, p["text"]))
            return {**result, "status": "yes_no", "source": best["text"]}

        reader = self.reader or load_reader()
        for passage in passages:
            found = reader(question=question, context=passage["text"], max_answer_len=40)
            if found["score"] >= MIN_CONFIDENCE and found["score"] > result["confidence"]:
                result.update(
                    status="found",
                    answer=found["answer"].strip(" .,;:"),
                    confidence=found["score"],
                    source=sentence_at(passage["sentences"], found["end"] - 1),
                )
        return result


def sentence_at(sentences: list[str], position: int) -> str:
    """Renvoie la phrase qui se trouve à cette position dans le passage."""
    for sentence in sentences:
        if position <= len(sentence):
            return sentence
        position -= len(sentence) + 1
    return sentences[-1]

"""
Étape 2b : résumé abstractif.
Le modèle français BARThez reformule le texte avec ses propres phrases.
"""

from functools import lru_cache

import numpy as np
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from src.extractive import textrank_scores

MODEL_NAME = "moussaKam/barthez-orangesum-abstract"
MAX_TOKENS = 900  # BARThez lit au maximum 1024 tokens à la fois


@lru_cache(maxsize=1)
def load_model():
    """Charge BARThez une seule fois (téléchargement au premier lancement)."""
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME).eval()
    return tokenizer, model


def summarize_part(text: str) -> str:
    """Résume un passage court, en une ou deux phrases."""
    tokenizer, model = load_model()
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=1024)
    with torch.no_grad():
        output = model.generate(
            **inputs, max_length=142, num_beams=4,
            no_repeat_ngram_size=3, early_stopping=True,
        )
    return tokenizer.decode(output[0], skip_special_tokens=True).strip()


def split_in_parts(sentences: list[str], sizes: list[int], n: int) -> list[str]:
    """Coupe le document en n parties de taille proche, sans couper de phrase."""
    parts = [[] for _ in range(n)]
    total, position = sum(sizes), 0
    for sentence, size in zip(sentences, sizes):
        parts[min(n - 1, position * n // total)].append(sentence)
        position += size
    return [" ".join(part) for part in parts if part]


def barthez(sentences: list[str], n: int = 3) -> str:
    """
    Résumé d'un document entier :
    1. si le document est très long, TextRank garde d'abord l'essentiel ;
    2. le texte est coupé en n parties ;
    3. BARThez résume chaque partie.
    """
    if not sentences:
        return ""

    tokenizer, _ = load_model()
    sizes = [len(tokenizer.encode(s, add_special_tokens=False)) for s in sentences]

    # 1. Document trop long : on garde les meilleures phrases jusqu'à la limite
    budget = n * MAX_TOKENS
    if sum(sizes) > budget:
        kept, used = [], 0
        for i in np.argsort(-textrank_scores(sentences), kind="stable"):
            if used + sizes[i] <= budget:
                kept.append(i)
                used += sizes[i]
        kept.sort()
        sentences, sizes = [sentences[i] for i in kept], [sizes[i] for i in kept]

    # 2. Document court : inutile de faire beaucoup de petites parties
    n = max(1, min(n, sum(sizes) // 100))

    # 3. Un petit résumé par partie
    return "\n\n".join(summarize_part(p) for p in split_in_parts(sentences, sizes, n))

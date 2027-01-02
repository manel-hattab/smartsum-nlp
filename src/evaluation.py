"""Mesure de la qualité d'un résumé : ROUGE-1, ROUGE-2 et ROUGE-L (F-mesure)."""

import re

import numpy as np
from rouge_score import rouge_scorer


class FrenchTokenizer:
    """Le découpage par défaut de ROUGE supprime les accents : on les garde."""

    def tokenize(self, text: str) -> list[str]:
        return re.findall(r"\w+", text.lower())


_scorer = rouge_scorer.RougeScorer(
    ["rouge1", "rouge2", "rougeL"], tokenizer=FrenchTokenizer()
)


def rouge(summary: str, reference: str) -> dict:
    """Compare un résumé généré à un résumé de référence (0 = rien, 1 = identique)."""
    scores = _scorer.score(reference, summary)
    return {name: score.fmeasure for name, score in scores.items()}


def confidence_interval(values) -> tuple[float, float]:
    """
    Intervalle de confiance à 95 % d'une moyenne (bootstrap) : on retire des
    articles au hasard 2000 fois et on regarde comment la moyenne varie.
    """
    values = np.asarray(values)
    draws = np.random.default_rng(42).integers(0, len(values), (2000, len(values)))
    low, high = np.percentile(values[draws].mean(axis=1), [2.5, 97.5])
    return float(low), float(high)

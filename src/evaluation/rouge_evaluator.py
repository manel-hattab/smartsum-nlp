import re

from rouge_score import rouge_scorer


class FrenchTokenizer:
    """Tokenizer for French ROUGE: lowercase, keeps accented letters."""

    def tokenize(self, text: str) -> list[str]:
        return re.findall(r"\w+", text.lower())


_SCORER = rouge_scorer.RougeScorer(
    ["rouge1", "rouge2", "rougeL"],
    use_stemmer=False,
    tokenizer=FrenchTokenizer(),
)


def calculate_rouge(prediction: str, reference: str) -> dict:
    """
    Calcule ROUGE-1, ROUGE-2 et ROUGE-L (F-mesure) entre un résumé généré
    et un résumé de référence, avec une tokenisation adaptée au français.
    """
    scores = _SCORER.score(reference, prediction)

    return {
        "rouge1": scores["rouge1"].fmeasure,
        "rouge2": scores["rouge2"].fmeasure,
        "rougeL": scores["rougeL"].fmeasure,
    }
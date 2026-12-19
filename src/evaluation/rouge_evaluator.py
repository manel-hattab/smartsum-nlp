
from rouge_score import rouge_scorer


def calculate_rouge(prediction: str, reference: str) -> dict:
    """
    Calcule ROUGE-1, ROUGE-2 et ROUGE-L
    entre un résumé généré et un résumé de référence.
    """

    scorer = rouge_scorer.RougeScorer(
        ["rouge1", "rouge2", "rougeL"],
        use_stemmer=False
    )

    scores = scorer.score(reference, prediction)

    return {
        "rouge1": scores["rouge1"].fmeasure,
        "rouge2": scores["rouge2"].fmeasure,
        "rougeL": scores["rougeL"].fmeasure,
    }

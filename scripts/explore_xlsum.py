
from datasets import load_dataset

print("Chargement du corpus XL-Sum français...")

dataset = load_dataset(
    "csebuetnlp/xlsum",
    "french",
    split="test"
)

print("\nCorpus chargé avec succès !")
print("Nombre d'articles :", len(dataset))
print("Colonnes :", dataset.column_names)

# Afficher le premier article
article = dataset[0]

print("\n========== PREMIER ARTICLE ==========")
print("Titre :", article["title"])

print("\nTexte original :")
print(article["text"][:1500])

print("\nRésumé de référence :")
print(article["summary"])

print("\nURL :", article["url"])

import statistics

print("\n========== ANALYSE DU CORPUS ==========")

article_lengths = [
    len(item["text"].split()) for item in dataset
]

summary_lengths = [
    len(item["summary"].split()) for item in dataset
]

print("Nombre d'articles :", len(dataset))

print("\nLongueur des articles (mots) :")
print("Moyenne :", round(statistics.mean(article_lengths), 2))
print("Médiane :", statistics.median(article_lengths))
print("Minimum :", min(article_lengths))
print("Maximum :", max(article_lengths))

print("\nLongueur des résumés (mots) :")
print("Moyenne :", round(statistics.mean(summary_lengths), 2))
print("Médiane :", statistics.median(summary_lengths))
print("Minimum :", min(summary_lengths))
print("Maximum :", max(summary_lengths))

empty_articles = sum(
    1 for item in dataset if not item["text"].strip()
)

empty_summaries = sum(
    1 for item in dataset if not item["summary"].strip()
)

duplicate_ids = len(dataset) - len(set(dataset["id"]))
duplicate_texts = len(dataset) - len(set(dataset["text"]))

print("\nQualité des données :")
print("Articles vides :", empty_articles)
print("Résumés vides :", empty_summaries)
print("IDs dupliqués :", duplicate_ids)
print("Textes dupliqués :", duplicate_texts)

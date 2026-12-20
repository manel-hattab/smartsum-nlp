# Stratégie d'Évaluation - SmartSum

**Date:** 19 décembre 2026  
**Dataset:** XL-Sum French (BBC News Articles)

---

## 📊 Vue d'Ensemble

Ce document explique la stratégie d'évaluation adoptée pour comparer les méthodes de résumé automatique dans SmartSum.

---

## 🎯 Objectifs de l'Évaluation

1. **Comparer 4 méthodes** : Lead-3, TF-IDF, TextRank (extractifs) et mT5 (abstractif)
2. **Utiliser des métriques standardisées** : ROUGE-1, ROUGE-2, ROUGE-L
3. **Garantir la reproductibilité** : Seed fixe, mêmes données, même implémentation ROUGE
4. **Rester gérable sur CPU** : Évaluation réduite pour mT5

---

## 📐 Méthodologie

### Dataset: XL-Sum French

- **Source:** `csebuetnlp/xlsum` (Hugging Face)
- **Configuration:** `french`
- **Split:** `test`
- **Taille totale:** 1,086 articles

**Caractéristiques:**
- Articles de presse BBC en français
- Résumés de référence écrits par des journalistes
- Domaine: actualités internationales, politique, société

**⚠️ Limitation importante:**  
Les résultats sur XL-Sum ne représentent **pas** les performances sur des documents académiques (polycopiés, thèses, rapports). Le modèle mT5 a été entraîné spécifiquement sur XL-Sum.

---

## 🔬 Stratégie d'Évaluation

### Approche 1: Évaluation Complète (Extractif)

**Méthodes:** Lead-3, TF-IDF, TextRank  
**Nombre d'exemples:** 1,086 (test set complet)  
**Raison:** Ces méthodes sont rapides (~0.1-1 seconde par article)

**Scripts:**
- `scripts/evaluate_lead3.py --limit 1086`
- `scripts/evaluate_tfidf.py --limit 1086`
- `scripts/evaluate_textrank.py --limit 1086`

### Approche 2: Évaluation Réduite (Abstractif)

**Méthode:** mT5  
**Nombre d'exemples:** 50 (échantillon reproductible)  
**Seed aléatoire:** 42  
**Raison:** mT5 prend ~10 secondes par article sur CPU (3+ heures pour 1,086 exemples)

**Script:**
- `scripts/evaluate_comparison_50.py`

### Approche 3: Comparaison Équitable (4 Méthodes)

**Toutes les méthodes sont évaluées sur les MÊMES 50 exemples**

Cela permet de:
- Comparer équitablement les 4 approches
- Réduire le temps d'évaluation total
- Maintenir la reproductibilité (seed fixe)

**Script:**
- `scripts/evaluate_comparison_50.py` (évalue les 4 méthodes ensemble)

---

## 📏 Métriques ROUGE

### Implémentation
- **Bibliothèque:** `rouge-score` (Google)
- **Stemmer:** Désactivé (`use_stemmer=False`)
- **Métriques:** ROUGE-1, ROUGE-2, ROUGE-L
- **Mesure:** F-measure (moyenne harmonique de précision et rappel)

### Interprétation

| Métrique | Signification |
|----------|---------------|
| **ROUGE-1** | Chevauchement d'unigrammes (mots individuels) |
| **ROUGE-2** | Chevauchement de bigrammes (paires de mots consécutifs) |
| **ROUGE-L** | Plus longue sous-séquence commune (préserve l'ordre) |

**Scores typiques:**
- 0.30-0.40 : Bon pour résumé automatique
- 0.40-0.50 : Très bon
- > 0.50 : Excellent (rare en résumé automatique)

---

## ⚙️ Paramètres des Méthodes

### Méthodes Extractives

| Méthode | Paramètres |
|---------|------------|
| **Lead-3** | Extrait les 3 premières phrases |
| **TF-IDF** | `num_sentences=3` |
| **TextRank** | `num_sentences=3`, `similarity_threshold=0.1` |

### Méthode Abstractive

| Paramètre | Valeur | Note |
|-----------|--------|------|
| **Modèle** | `csebuetnlp/mT5_multilingual_XLSum` | Fine-tuné sur XL-Sum |
| **max_input_length** | 512 tokens | ⚠️ Tronque les documents longs |
| **max_output_length** | 84 tokens | ~1-2 phrases |
| **num_beams** | 4 | Beam search pour meilleure qualité |
| **no_repeat_ngram_size** | 2 | Évite répétitions |

**⚠️ Limitation critique:** mT5 ne traite que les **512 premiers tokens**. Les documents longs sont tronqués, ce qui peut perdre des informations importantes.

---

## 📂 Fichiers de Résultats

### Structure

```
results/
├── comparison_50_detailed_YYYYMMDD_HHMMSS.json    # Résultats détaillés par article
├── comparison_50_metrics_YYYYMMDD_HHMMSS.json     # Métriques agrégées
└── comparison_50_per_article_YYYYMMDD_HHMMSS.csv  # Format tabulaire
```

### Contenu JSON Détaillé

```json
{
  "metadata": {
    "evaluation_date": "2026-12-19T...",
    "num_examples": 50,
    "random_seed": 42,
    "selected_indices": [12, 45, 67, ...],
    "model_load_time": 7.5
  },
  "parameters": {
    "extractive_num_sentences": 3,
    "mt5_max_input_length": 512,
    ...
  },
  "per_article_results": [
    {
      "sample_idx": 0,
      "dataset_idx": 12,
      "reference": "...",
      "methods": {
        "lead3": {"prediction": "...", "rouge1": 0.42, ...},
        "tfidf": {"prediction": "...", "rouge1": 0.38, ...},
        "textrank": {"prediction": "...", "rouge1": 0.40, ...},
        "mt5": {"prediction": "...", "rouge1": 0.45, ...}
      }
    },
    ...
  ],
  "aggregate_metrics": {
    "lead3": {"rouge1": 0.35, "rouge2": 0.16, ...},
    "tfidf": {"rouge1": 0.37, "rouge2": 0.17, ...},
    "textrank": {"rouge1": 0.38, "rouge2": 0.18, ...},
    "mt5": {"rouge1": 0.40, "rouge2": 0.19, ...}
  }
}
```

---

## 🔄 Reproductibilité

### Garanties

1. **Seed fixe:** `random.seed(42)` pour sélection des 50 exemples
2. **Indices sauvegardés:** Les indices exacts sont stockés dans le JSON
3. **Même implémentation ROUGE:** `src/evaluation/rouge_evaluator.py`
4. **Mêmes données:** Tous utilisent XL-Sum French test split
5. **Paramètres documentés:** Tous les hyperparamètres sont enregistrés

### Réexécuter l'Évaluation

```bash
# Évaluation comparative des 4 méthodes (50 exemples)
python scripts/evaluate_comparison_50.py

# Évaluation complète d'une méthode extractive (1086 exemples)
python scripts/evaluate_lead3.py --limit 1086
python scripts/evaluate_tfidf.py --limit 1086
python scripts/evaluate_textrank.py --limit 1086
```

---

## ⚠️ Limitations et Avertissements

### 1. Représentativité du Dataset

**XL-Sum représente uniquement des articles de presse BBC.**

Les performances observées ne s'appliquent **pas** directement à:
- Documents académiques (polycopiés, thèses)
- Rapports techniques
- Documentation logicielle
- Transcriptions de cours

### 2. Limitation de mT5

**Entrée tronquée à 512 tokens (~300-400 mots français).**

Pour des documents longs:
- Seul le début est résumé
- Les informations en fin de document sont perdues
- Solution future: Stratégie map-reduce ou modèle Longformer

### 3. Biais d'Entraînement

mT5 a été **fine-tuné spécifiquement sur XL-Sum**, ce qui lui donne un avantage sur ce dataset par rapport aux méthodes extractives non supervisées.

Sur d'autres types de documents, l'avantage pourrait être moindre ou inversé.

### 4. Échantillon Réduit pour mT5

L'évaluation sur 50 exemples donne une **estimation** des performances de mT5, mais avec une variance plus élevée qu'une évaluation sur 1,086 exemples.

**Intervalle de confiance approximatif:** ±0.02-0.03 sur les scores ROUGE.

---

## 📈 Interprétation des Résultats

### Comparaison Extractif vs Abstractif

**Extractif (Lead-3, TF-IDF, TextRank):**
- ✅ Rapide (< 1s par article)
- ✅ Préserve la formulation originale
- ✅ Pas de hallucination
- ❌ Peut être redondant
- ❌ Pas de reformulation
- ❌ Dépend de la structure du document

**Abstractif (mT5):**
- ✅ Reformulation naturelle
- ✅ Résumés plus concis
- ✅ Synthèse multi-phrases
- ❌ Plus lent (10s par article)
- ❌ Risque d'hallucination
- ❌ Nécessite GPU pour production

### Quand Utiliser Chaque Méthode?

| Contexte | Méthode Recommandée |
|----------|---------------------|
| **Articles de presse** | mT5 (meilleur ROUGE) |
| **Documents académiques** | TF-IDF ou TextRank (structure variable) |
| **Résumé en temps réel** | Lead-3 (le plus rapide) |
| **Fidélité absolue requise** | Extractif (pas de reformulation) |
| **Production à grande échelle** | Extractif (plus rapide, moins de ressources) |

---

## 🎓 Références

### Dataset
- **XL-Sum:** Hasan et al. (2021). "XL-Sum: Large-Scale Multilingual Abstractive Summarization for 44 Languages"
- **Lien:** https://huggingface.co/datasets/csebuetnlp/xlsum

### Modèle
- **mT5:** Xue et al. (2021). "mT5: A Massively Multilingual Pre-trained Text-to-Text Transformer"
- **Fine-tuning:** Sur XL-Sum multilingue
- **Lien:** https://huggingface.co/csebuetnlp/mT5_multilingual_XLSum

### Métriques
- **ROUGE:** Lin (2004). "ROUGE: A Package for Automatic Evaluation of Summaries"
- **Implémentation:** https://github.com/google-research/google-research/tree/master/rouge

---

## ✅ Checklist de Validation

Avant de publier les résultats, vérifier:

- [ ] Les 4 méthodes utilisent les mêmes 50 exemples
- [ ] Le seed est fixe et documenté
- [ ] Les indices sélectionnés sont sauvegardés
- [ ] L'implémentation ROUGE est identique pour toutes les méthodes
- [ ] Les paramètres sont documentés
- [ ] Les limitations sont clairement expliquées
- [ ] Le temps d'exécution est enregistré
- [ ] Les échecs éventuels sont documentés
- [ ] Le dataset source est cité

---

**Dernière mise à jour:** 2026-12-19  
**Responsable:** Équipe SmartSum

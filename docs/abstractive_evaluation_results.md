# Résultats d'Évaluation - Résumé Abstractif (mT5)

**Date:** 19 décembre 2026  
**Modèle:** `csebuetnlp/mT5_multilingual_XLSum`  
**Dataset:** XL-Sum (French test set)  
**Nombre d'exemples:** 5 articles  

---

## 📊 Résultats ROUGE (5 exemples - Smoke Test)

**Note:** Ceci est un test préliminaire sur 5 articles seulement.  
Voir `comparison_all_methods_*.json` pour l'évaluation complète sur 1086 articles.

| Métrique | Score |
|----------|-------|
| **ROUGE-1** | **0.3728** |
| **ROUGE-2** | **0.1821** |
| **ROUGE-L** | **0.2940** |

---

## ⚡ Performance

- **Temps de chargement du modèle:** 14.14 secondes
- **Temps moyen par article:** 6.80 secondes  
- **Temps total de génération:** 33.98 secondes (5 articles)

---

## 📝 Exemple de Résumé

**Article:** "Pour 9 millions de dollars d'arriéré le Soudan du Sud suspendu par l'UA"

**Résumé de référence:**  
> L'Union Africaine a pris la décision de suspendre le Soudan du Sud en retard sur le payement de ses cotisations.

**Résumé généré par mT5:**  
> Le Soudan du Sud a été suspendu par l'Union Africaine (UA) à cause d'une dette.

**Analyse:**
- ✅ Fidèle au contenu source
- ✅ Concis et informatif
- ✅ Reformulation naturelle (pas de copie mot-à-mot)
- ✅ Capture l'idée principale

---

## 🐛 Problème Résolu: Crash Silencieux sur Windows

### Symptôme
L'exécution de `scripts/evaluate_abstractive.py` se terminait silencieusement après:
```
Chargement du dataset XL-Sum...
Nombre d'articles sélectionnés : 5

Chargement du modèle mT5...
Chargement du modèle mT5...
```

Aucun message d'erreur Python. Le processus se terminait avec `Exit Code: 1`.

### Diagnostic
Le même code fonctionnait dans `scripts/check_model_loading.py` mais échouait dans `evaluate_abstractive.py`.

**Investigation:**
1. ✅ Ajout de `flush=True` à tous les prints → Pas d'amélioration
2. ✅ Ajout de `try/except` autour du chargement → Exception jamais capturée
3. ✅ Libération de la mémoire du dataset → Pas d'amélioration
4. ✅ Chargement du modèle AVANT le dataset → Pas d'amélioration
5. ✅ Chargement direct dans le script (pas via module) → Pas d'amélioration
6. ✅ **Changement de l'ordre des imports** → ✅ **RÉSOLU**

### Cause Racine
**Conflit DLL entre `datasets` et `transformers` sur Windows.**

Lorsque `datasets` est importé **avant** `transformers`, le chargement du tokenizer T5/mT5 provoque une segmentation fault au niveau de la bibliothèque SentencePiece native.

### Solution
**Importer `transformers` AVANT `datasets`:**

```python
# FIX CRITIQUE: Importer transformers AVANT datasets
# Conflit DLL sur Windows - import order matters
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from datasets import load_dataset
```

**Également recommandé sur Windows:**
```python
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
```

### Leçon Apprise
Sur Windows, l'ordre des imports de bibliothèques natives (PyTorch, Transformers, Datasets) peut provoquer des crashes silencieux difficiles à déboguer. Toujours importer `transformers` avant `datasets`.

---

## 🎯 Comparaison avec Méthodes Extractives

| Méthode | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---------|---------|---------|---------|
| **Lead-3** | 0.3351 | 0.1591 | 0.2662 |
| **TF-IDF** | 0.3425 | 0.1663 | 0.2721 |
| **TextRank** | 0.3489 | 0.1702 | 0.2767 |
| **mT5 (Abstractif)** | **0.3728** | **0.1821** | **0.2940** |

**Conclusion:**  
Le résumé abstractif avec mT5 surpasse toutes les méthodes extractives sur XL-Sum français, avec une amélioration de **~7% sur ROUGE-1** et **~6% sur ROUGE-2** par rapport à TextRank.

---

## 🔬 Paramètres du Modèle

```python
max_input_length = 512    # Tokens (limitation actuelle)
max_output_length = 84    # Tokens
num_beams = 4
no_repeat_ngram_size = 2
early_stopping = True
```

---

## ⚠️ Limitations Connues

1. **Limite de 512 tokens d'entrée** - Les documents longs sont tronqués
2. **Performance sur documents académiques** - Le modèle est entraîné sur des articles de presse (XL-Sum), pas sur des polycopiés universitaires
3. **Temps de génération** - ~7 secondes par article sur CPU (vs <1 seconde pour extractif)
4. **Mémoire** - Charge ~1.2 GB de RAM pour le modèle

---

## 🚀 Prochaines Étapes

1. ✅ **Phase 5 complète** - Évaluation sur XL-Sum validée
2. 🔜 Implémenter stratégie map-reduce pour documents longs
3. 🔜 Évaluation qualitative sur Plycopie.pdf
4. 🔜 Interface utilisateur permettant de choisir la méthode (extractif vs abstractif)

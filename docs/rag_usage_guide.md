# Guide d'Utilisation - Système RAG QA

## 🚀 Démarrage Rapide

### Installation

Les dépendances sont déjà dans `requirements.txt`. Le modèle CamemBERT se télécharge automatiquement au premier usage (~440 MB).

### Exemple Minimal

```python
from src.qa.rag_pipeline import RAGPipeline

# 1. Créer le pipeline
rag = RAGPipeline()

# 2. Indexer un document
rag.index_document("data/Plycopie.pdf")

# 3. Poser une question
result = rag.answer_question("Quel est le niveau concerné ?")

# 4. Afficher la réponse
if result['has_answer']:
    print(f"Réponse: {result['answer']}")
    print(f"Confiance: {result['confidence']:.1%}")
else:
    print(f"Pas de réponse: {result['reason']}")
```

---

## 📋 Scripts de Test Disponibles

### 1. Test sur Plycopie.pdf

```bash
# Windows
.venv\Scripts\python.exe scripts\test_rag_on_plycopie.py

# Linux/Mac
.venv/bin/python scripts/test_rag_on_plycopie.py
```

**Contenu:**
- 10 questions variées sur le polycopié
- Mesure de performance
- Export des résultats en JSON

**Sortie:**
- `results/rag_plycopie_test.json` - Résultats détaillés
- Affichage console: Questions, réponses, passages sources

---

### 2. Test Simple

```bash
.venv\Scripts\python.exe scripts\test_rag_simple.py
```

**Contenu:**
- Document synthétique (chat nommé Whiskers)
- 8 questions (réponses présentes et absentes)
- Validation end-to-end rapide

---

### 3. Test avec Fichier Personnalisé

```bash
.venv\Scripts\python.exe scripts\test_rag_real_file.py
```

Utilise `data/test_qa.txt` - Modifiez ce fichier pour tester votre propre contenu.

---

## 🎯 Exemples d'Utilisation

### Exemple 1: Question Simple

```python
from src.qa.rag_pipeline import RAGPipeline

rag = RAGPipeline()
rag.index_document("mon_document.pdf")

result = rag.answer_question("Qui est l'auteur ?")

print(result['answer'])  # "Victor Hugo"
print(result['confidence'])  # 0.95
```

### Exemple 2: Avec Passages Sources

```python
result = rag.answer_question("Quelle est la capitale ?", return_context=True)

if result['has_answer']:
    print(f"Réponse: {result['answer']}")
    
    print("\nPassages sources:")
    for i, passage in enumerate(result['retrieved_passages'], 1):
        print(f"{i}. (Pertinence: {passage['relevance_score']:.1%})")
        print(f"   {passage['text'][:200]}...")
```

### Exemple 3: Batch de Questions

```python
questions = [
    "Quel est le sujet principal ?",
    "Qui sont les auteurs ?",
    "Quelle est la date de publication ?"
]

results = rag.batch_answer(questions)

for r in results:
    print(f"Q: {r['question']}")
    print(f"R: {r['answer'] if r['has_answer'] else 'Pas de réponse'}")
    print()
```

### Exemple 4: Ajuster le Seuil de Confiance

```python
# Seuil élevé = moins de réponses mais plus sûres
rag_strict = RAGPipeline(confidence_threshold=0.3)

# Seuil bas = plus de réponses mais risque de faux positifs
rag_permissive = RAGPipeline(confidence_threshold=0.05)
```

### Exemple 5: Ajuster le Retrieval

```python
# Récupérer plus de passages = meilleure couverture
rag = RAGPipeline(top_k_retrieval=5)

# Avec score minimum
result = rag.answer_question(
    "Question ?",
    min_retrieval_score=0.5  # Ignorer passages peu pertinents
)
```

---

## ⚙️ Configuration Avancée

### Paramètres du Pipeline

```python
RAGPipeline(
    chunk_size=3,              # Phrases par chunk
    overlap=1,                 # Chevauchement entre chunks
    top_k_retrieval=3,         # Nombre de passages à récupérer
    qa_model_name="etalab-ia/camembert-base-squadFR-fquad-piaf",
    confidence_threshold=0.1   # Seuil de confiance minimum
)
```

### Choix de chunk_size

- **2-3 phrases:** Documents courts, questions précises
- **3-5 phrases:** Usage général (recommandé)
- **5-7 phrases:** Documents longs, questions larges

### Choix de overlap

- **0:** Pas de chevauchement (plus rapide)
- **1:** Chevauchement léger (recommandé)
- **2+:** Chevauchement important (meilleure couverture)

### Choix de top_k_retrieval

- **1-2:** Questions très spécifiques
- **3:** Usage général (recommandé)
- **5+:** Questions nécessitant plusieurs passages

---

## 🔍 Comprendre les Résultats

### Format de Résultat Complet

```python
{
    "question": "Quelle est la capitale de la France ?",
    "answer": "Paris",
    "confidence": 0.98,
    "has_answer": True,
    "reason": None,
    
    "retrieved_passages": [
        {
            "text": "La capitale de la France est Paris...",
            "relevance_score": 0.85,
            "sentence_range": "10-12",
            "num_sentences": 3
        },
        ...
    ],
    
    "all_candidate_answers": [
        {"answer": "Paris", "confidence": 0.98},
        {"answer": "capitale française", "confidence": 0.45}
    ]
}
```

### Interprétation des Scores

**Confidence (QA):**
- `0.8 - 1.0`: Très fiable
- `0.5 - 0.8`: Fiable
- `0.2 - 0.5`: Incertain
- `0.0 - 0.2`: Peu fiable

**Relevance Score (Retrieval):**
- `0.5 - 1.0`: Très pertinent
- `0.3 - 0.5`: Pertinent
- `0.1 - 0.3`: Peu pertinent
- `0.0 - 0.1`: Non pertinent

### Raisons d'Absence de Réponse

1. **"Aucun passage pertinent trouvé"**
   - Le sujet de la question n'est pas dans le document
   - Essayez de reformuler la question
   - Vérifiez que le document contient bien l'information

2. **"Pas de réponse trouvée dans les passages pertinents"**
   - Le sujet est présent mais pas la réponse exacte
   - Essayez d'augmenter `top_k_retrieval`
   - La réponse peut nécessiter synthèse multi-passages

3. **"Confiance insuffisante"**
   - Une réponse existe mais le score est bas
   - Consultez `result['answer']` quand même
   - Ajustez `confidence_threshold` si nécessaire

---

## 🐛 Dépannage

### Problème: Modèle ne se charge pas

**Symptômes:** Erreur au premier `answer_question()`

**Solutions:**
1. Vérifiez la connexion Internet (téléchargement du modèle)
2. Vérifiez l'espace disque (~1 GB nécessaire)
3. Essayez de pré-charger:
   ```python
   rag.qa_model.load_model()
   ```

### Problème: Réponses toujours absentes

**Causes possibles:**
1. Seuil de confiance trop élevé
   ```python
   rag = RAGPipeline(confidence_threshold=0.05)
   ```

2. Retrieval trop restrictif
   ```python
   result = rag.answer_question(q, min_retrieval_score=0.0)
   ```

3. Questions mal formulées
   - Préférez questions directes et factuelles
   - Évitez questions trop abstraites ou d'opinion

### Problème: Réponses incorrectes

**Causes possibles:**
1. Passages récupérés non pertinents
   - Augmentez `top_k_retrieval`
   - Vérifiez `retrieved_passages` dans le résultat

2. Réponse ambiguë dans le texte
   - Le modèle extrait le passage le plus probable
   - Consultez `all_candidate_answers` pour alternatives

3. Formulation de la question
   - Reformulez pour être plus précis
   - Utilisez les mots exacts du document si possible

### Problème: Lenteur

**Solutions:**
1. Le premier appel est lent (chargement modèle) - c'est normal
2. Réduisez `top_k_retrieval` si trop de passages
3. Le retrieval TF-IDF est rapide, la lenteur vient du QA
4. Considérez un batch:
   ```python
   results = rag.batch_answer(questions)  # Modèle chargé 1× seulement
   ```

---

## 📊 Bonnes Pratiques

### Pour Documents Académiques (Plycopie, etc.)

✅ **Faire:**
- Questions factuelles directes
- "Quel est...", "Qui est...", "Quand..."
- Vérifier les passages sources
- Ajuster seuil selon besoin de précision

❌ **Éviter:**
- Questions nécessitant synthèse complexe
- Questions d'opinion ou abstraites
- Questions sur information non présente

### Pour Articles de Presse

✅ **Faire:**
- Questions 5W1H (Who, What, When, Where, Why, How)
- chunk_size=2-3 (articles courts)
- top_k_retrieval=2-3

### Pour Documents Longs (>1000 phrases)

✅ **Faire:**
- Augmenter chunk_size (4-5)
- Augmenter overlap (2)
- Augmenter top_k_retrieval (5)
- Utiliser min_retrieval_score pour filtrer

---

## 🎓 Évaluation de la Qualité

### Métriques à Calculer

```python
# Précision: % de réponses correctes parmi celles données
correct_answers = sum(1 for r in results if r['is_correct'])
answered = sum(1 for r in results if r['has_answer'])
precision = correct_answers / answered if answered > 0 else 0

# Rappel: % de questions répondues parmi celles ayant une réponse
total_with_answer = sum(1 for r in results if r['should_have_answer'])
recall = answered / total_with_answer if total_with_answer > 0 else 0

# F1-Score
f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
```

### Questions de Test Suggérées

**Basiques (doivent marcher):**
- Noms propres: "Qui est X ?"
- Dates: "Quand s'est passé Y ?"
- Lieux: "Où est situé Z ?"
- Nombres: "Combien de... ?"

**Intermédiaires:**
- Causes: "Pourquoi... ?"
- Méthodes: "Comment... ?"
- Listes: "Quels sont les X ?"

**Avancées (peuvent échouer):**
- Synthèse: "Résumez..."
- Comparaison: "Quelle différence entre X et Y ?"
- Déduction: "Que peut-on conclure ?"

---

## 📞 Support

Pour toute question sur l'utilisation du système RAG:

1. Consultez `docs/rag_architecture.md` pour détails techniques
2. Vérifiez les tests unitaires dans `tests/test_*.py`
3. Examinez les scripts d'exemple dans `scripts/test_rag_*.py`

---

**Version:** 1.0  
**Date:** 2026-12-20  
**Projet:** SmartSum - Phase 6 (RAG QA)

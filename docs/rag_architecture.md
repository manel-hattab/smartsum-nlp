# Architecture RAG (Retrieval-Augmented Generation) - SmartSum

**Date:** 20 décembre 2026  
**Phase:** 6 - Question Answering  
**Statut:** Implémenté

---

## 🎯 Objectif

Permettre aux utilisateurs de poser des questions sur un document français (PDF/TXT) et obtenir des réponses précises extraites directement du document, avec indication des passages sources.

---

## 🏗️ Architecture Globale

```
Document (PDF/TXT)
        ↓
   [Preprocessing]  ← Réutilise pipeline existant
        ↓
   Sentences list
        ↓
   [Chunking] ← DocumentRetriever
        ↓
   Chunks (3 phrases par défaut)
        ↓
   [TF-IDF Indexing] ← Vectorisation
        ↓
   Vector Index
        
User Question →  [Retrieval] → Top-K relevant chunks
                      ↓
                 [QA Model] ← CamemBERT FQuAD
                      ↓
                  Answer + Confidence + Sources
```

---

## 📦 Modules Implémentés

### 1. `src/qa/retriever.py` - DocumentRetriever

**Rôle:** Indexation et récupération de passages pertinents

**Fonctionnalités:**
- Découpage du document en chunks (phrases groupées)
- Indexation TF-IDF pour retrieval rapide
- Recherche par similarité cosinus
- Support des documents de toute taille

**Paramètres:**
```python
DocumentRetriever(
    chunk_size=3,      # Nombre de phrases par chunk
    overlap=1          # Chevauchement entre chunks
)
```

**Méthodes principales:**
```python
# Indexer un document
retriever.index_document(sentences: List[str])

# Récupérer passages pertinents
chunks = retriever.retrieve(
    question="Quelle est la question ?",
    top_k=3,              # Nombre de passages à retourner
    min_score=0.0         # Score minimum de similarité
)
```

**Avantages:**
- ✅ CPU uniquement, pas de GPU nécessaire
- ✅ Très rapide (~1 seconde pour indexer 2000 phrases)
- ✅ Pas de téléchargement de modèle lourd
- ✅ Support français avec accents

---

### 2. `src/qa/qa_model.py` - QuestionAnswerer

**Rôle:** Extraction de réponse depuis les passages récupérés

**Modèle utilisé:**
- **Nom:** `etalab-ia/camembert-base-squadFR-fquad-piaf`
- **Type:** Extractif (extrait la réponse exacte du texte)
- **Entraînement:** FQuAD (French Question Answering Dataset)
- **Taille:** ~440 MB
- **Performance:** Adapté au français, bonne précision

**Paramètres:**
```python
QuestionAnswerer(
    model_name="etalab-ia/camembert-base-squadFR-fquad-piaf",
    confidence_threshold=0.1  # Seuil minimum de confiance
)
```

**Méthodes principales:**
```python
# Répondre à une question sur un contexte
answers = qa_model.answer_question(
    question="Qui est l'auteur ?",
    context="Le livre a été écrit par Victor Hugo.",
    top_k=1
)

# Répondre sur plusieurs contextes
answers = qa_model.answer_from_multiple_contexts(
    question="Quelle est la capitale ?",
    contexts=[context1, context2, context3],
    aggregate=True  # Agréger réponses similaires
)
```

**Détection d'insuffisance d'information:**
```python
has_answer = qa_model.has_sufficient_confidence(answers)
# → True si confiance >= threshold, False sinon
```

**Avantages:**
- ✅ Extractif → Pas d'hallucinations (contrairement à mT5)
- ✅ Réponses précises avec positions dans le texte
- ✅ Score de confiance fiable
- ✅ Support natif du français

---

### 3. `src/qa/rag_pipeline.py` - RAGPipeline

**Rôle:** Pipeline complet intégrant preprocessing, retrieval et QA

**Paramètres:**
```python
RAGPipeline(
    chunk_size=3,
    overlap=1,
    top_k_retrieval=3,
    qa_model_name="etalab-ia/camembert-base-squadFR-fquad-piaf",
    confidence_threshold=0.1
)
```

**Utilisation:**
```python
from src.qa.rag_pipeline import RAGPipeline

# 1. Initialiser
rag = RAGPipeline()

# 2. Indexer un document
rag.index_document("data/mon_document.pdf")

# 3. Poser une question
result = rag.answer_question("Quel est le sujet principal ?")

# 4. Exploiter le résultat
if result['has_answer']:
    print(f"Réponse: {result['answer']}")
    print(f"Confiance: {result['confidence']:.1%}")
    
    # Passages sources
    for passage in result['retrieved_passages']:
        print(f"Source (pertinence {passage['relevance_score']:.1%}):")
        print(f"  {passage['text']}")
else:
    print(f"Pas de réponse: {result['reason']}")
```

**Format de résultat:**
```python
{
    "question": "...",
    "answer": "..." | None,
    "confidence": 0.0-1.0,
    "has_answer": True | False,
    "reason": None | "...",  # Si pas de réponse
    "retrieved_passages": [
        {
            "text": "...",
            "relevance_score": 0.0-1.0,
            "sentence_range": "0-2",
            "num_sentences": 3
        },
        ...
    ],
    "all_candidate_answers": [...]  # Si plusieurs réponses possibles
}
```

---

## ⚙️ Configuration Recommandée

### Pour Documents Courts (<100 phrases)
```python
RAGPipeline(
    chunk_size=2,
    overlap=1,
    top_k_retrieval=2,
    confidence_threshold=0.1
)
```

### Pour Documents Moyens (100-1000 phrases)
```python
RAGPipeline(
    chunk_size=3,
    overlap=1,
    top_k_retrieval=3,
    confidence_threshold=0.1
)
```

### Pour Documents Longs (>1000 phrases)
```python
RAGPipeline(
    chunk_size=5,
    overlap=2,
    top_k_retrieval=5,
    confidence_threshold=0.15
)
```

---

## 🔄 Flux de Traitement

### Indexation (Une fois par document)

1. **Preprocessing**
   - Extraction PDF/TXT → `load_document()`
   - Nettoyage → `clean_text()`
   - Segmentation → `split_sentences()`

2. **Chunking**
   - Regroupement en chunks de N phrases
   - Overlap optionnel pour continuité

3. **Indexation TF-IDF**
   - Vectorisation des chunks
   - Création de l'index de similarité

**Temps:** ~1-5 secondes pour Plycopie.pdf (2134 phrases)

### Question-Answering (Par question)

1. **Retrieval**
   - Vectorisation de la question
   - Calcul similarité cosinus avec chunks
   - Sélection top-K chunks

2. **QA Extractif**
   - Pour chaque chunk récupéré:
     - Extraction de la réponse
     - Calcul du score de confiance
   - Agrégation des réponses

3. **Post-traitement**
   - Vérification du seuil de confiance
   - Formatage du résultat
   - Ajout des passages sources

**Temps:** ~1-3 secondes par question (après chargement modèle)

---

## ✅ Gestion de l'Incertitude

### 3 Niveaux de Détection

1. **Aucun passage pertinent**
   ```python
   {
       "has_answer": False,
       "reason": "Aucun passage pertinent trouvé dans le document."
   }
   ```
   → La question porte sur un sujet absent du document

2. **Passages pertinents mais pas de réponse extractible**
   ```python
   {
       "has_answer": False,
       "reason": "Pas de réponse trouvée dans les passages pertinents."
   }
   ```
   → Le sujet est présent mais la réponse exacte n'est pas formulée

3. **Réponse trouvée mais confiance insuffisante**
   ```python
   {
       "has_answer": False,
       "answer": "réponse potentielle",
       "confidence": 0.08,
       "reason": "Confiance insuffisante."
   }
   ```
   → Réponse possible mais score < seuil

### Ajustement du Seuil

- **Seuil bas (0.05-0.10):** Plus de réponses, risque de faux positifs
- **Seuil moyen (0.10-0.20):** Équilibre (recommandé)
- **Seuil élevé (0.20-0.50):** Moins de réponses, haute précision

---

## 🧪 Tests Implémentés

### Tests Unitaires

**`tests/test_retriever.py`** (13 tests)
- ✅ Chunking avec overlap
- ✅ Indexation TF-IDF
- ✅ Retrieval par similarité
- ✅ Filtrage par score minimum
- ✅ Support accents français
- ✅ Documents longs

**`tests/test_qa_model.py`**
- Chargement modèle
- Réponses sur contexte unique/multiple
- Filtrage par confiance
- Agrégation de réponses

**`tests/test_rag_pipeline.py`**
- Pipeline complet
- Indexation PDF/TXT
- Batch de questions
- Gestion d'erreurs

### Tests d'Intégration

**`scripts/test_rag_simple.py`**
- Test sur petit document synthétique
- 8 questions (réponses présentes/absentes)
- Vérification end-to-end

**`scripts/test_rag_on_plycopie.py`**
- Test sur Plycopie.pdf réel
- 10 questions diversifiées
- Mesure de performance
- Export résultats JSON

---

## 📊 Performance Attendue

### Temps d'Exécution (CPU, Plycopie.pdf)

| Étape | Temps | Remarque |
|-------|-------|----------|
| Indexation | ~2s | Une fois par document |
| Chargement modèle QA | ~5s | Une fois par session |
| Question (retrieval) | ~0.1s | Par question |
| Question (QA) | ~1-2s | Par question |
| **Total première question** | **~8s** | Incluant chargement |
| **Questions suivantes** | **~1-2s** | Modèle déjà chargé |

### Qualité Attendue

**Sur documents académiques (comme Plycopie.pdf):**
- Questions factuelles directes: **70-85% de réussite**
- Questions multi-parties: **50-70% de réussite**
- Détection absence de réponse: **80-90% de réussite**

**Comparaison avec mT5 (abstractif):**
- ✅ **Pas d'hallucinations** (extractif)
- ✅ **Passages sources identifiables**
- ✅ **10× plus rapide**
- ⚠️ Moins de reformulation naturelle

---

## 🛠️ Limitations

### Limitations Techniques

1. **Réponses extractives uniquement**
   - Ne peut pas synthétiser ou résumer
   - Extrait exactement les mots du document
   - Pas de reformulation

2. **Contexte limité**
   - CamemBERT: max 512 tokens (~1800 caractères)
   - Les chunks très longs sont tronqués
   - Peut manquer des réponses nécessitant contexte large

3. **Questions nécessitant raisonnement**
   - Pas de calcul ou déduction
   - Pas de comparaison entre passages distants
   - Pas de réponse "oui/non" si non explicite

4. **Dépendance à la formulation**
   - Sensible à la façon dont la question est posée
   - Meilleur avec questions directes et factuelles

### Limitations du Modèle

1. **Entraînement FQuAD**
   - Optimisé pour questions factuelles
   - Moins bon sur questions abstraites ou d'opinion
   - Biais vers réponses courtes (noms, dates, lieux)

2. **Pas de knowledge externe**
   - Ne peut répondre que depuis le document fourni
   - Pas d'information générale ou de contexte externe

---

## 🔄 Comparaison avec Summarization

| Aspect | Summarization (Phase 5) | RAG QA (Phase 6) |
|--------|-------------------------|------------------|
| **Objectif** | Résumé global du document | Réponse à question spécifique |
| **Source** | Document complet → Résumé court | Document complet → Passage + Réponse |
| **Méthode** | Extractive (TextRank) ou Abstractive (mT5) | Retrieval (TF-IDF) + Extractive QA |
| **Hallucinations** | ⚠️ mT5 oui, TextRank non | ✅ Non (extractif) |
| **Fidélité** | ⚠️ mT5 faible, TextRank élevée | ✅ Élevée |
| **Temps CPU** | TextRank: 1s, mT5: 13 min | 1-2s par question |
| **Use case** | Vue d'ensemble du document | Information spécifique |

**Recommandation:**
- **Summarization (TextRank)** pour aperçu rapide
- **RAG QA** pour recherche d'information précise

---

## 🚀 Utilisation Pratique

### Exemple 1: Document Académique

```python
from src.qa.rag_pipeline import RAGPipeline

# Initialiser
rag = RAGPipeline()

# Indexer le polycopié
rag.index_document("data/Plycopie.pdf")

# Questions typiques
questions = [
    "Quel est le niveau concerné ?",
    "Quels sont les objectifs de l'enseignement ?",
    "Quel est le volume horaire ?",
    "Quelles sont les modalités d'évaluation ?"
]

for q in questions:
    result = rag.answer_question(q)
    if result['has_answer']:
        print(f"Q: {q}")
        print(f"R: {result['answer']} ({result['confidence']:.0%})")
```

### Exemple 2: Article de Presse

```python
# Indexer un article
rag = RAGPipeline(chunk_size=2, overlap=1, top_k_retrieval=2)
rag.index_document("article.txt")

# Questions journalistiques
result = rag.answer_question("Qui a fait cette déclaration ?")
result = rag.answer_question("Quand cela s'est-il passé ?")
result = rag.answer_question("Où était l'événement ?")
```

### Exemple 3: Batch Processing

```python
# Plusieurs questions d'un coup
questions = [...]
results = rag.batch_answer(questions)

# Exporter en JSON
import json
with open("resultats_qa.json", "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
```

---

## 📝 Améliorations Futures Possibles

### Court Terme

1. **Affichage des sources dans UI**
   - Highlighting des passages sources
   - Navigation vers position dans document

2. **Cache des embeddings**
   - Sauvegarder l'index pour réutilisation
   - Éviter réindexation à chaque session

3. **Meilleure agrégation multi-passages**
   - Combiner réponses de plusieurs chunks
   - Synthèse de réponses partielles

### Moyen Terme

1. **Support questions multi-hop**
   - Réponses nécessitant plusieurs passages
   - Chaînage de raisonnement

2. **Réponses oui/non explicites**
   - Classification oui/non/peut-être
   - Explication de la réponse

3. **Fine-tuning sur domaine spécifique**
   - Adapter CamemBERT aux documents académiques
   - Améliorer précision sur vocabulaire technique

### Long Terme

1. **RAG hybride**
   - Extractif pour précision
   - Abstractif pour reformulation
   - Meilleur des deux mondes

2. **Knowledge graph**
   - Extraction d'entités et relations
   - Raisonnement sur graphe

---

## 🎓 Pour le Rapport Académique

### Points Clés à Mentionner

1. **Architecture modulaire**
   - Retrieval (TF-IDF) + QA (CamemBERT)
   - Réutilisation du preprocessing existant
   - CPU-only, local, pas de cloud

2. **Choix techniques justifiés**
   - TF-IDF: Rapide, interprétable, pas de GPU
   - CamemBERT FQuAD: État de l'art français, extractif
   - Pas mT5: Hallucinations observées en Phase 5

3. **Avantages vs Limitations**
   - ✅ Pas d'hallucinations
   - ✅ Passages sources identifiables
   - ✅ Rapide (~1s par question)
   - ⚠️ Réponses extractives uniquement
   - ⚠️ Pas de synthèse multi-passages

4. **Évaluation**
   - Tests unitaires (retrieval, QA, pipeline)
   - Tests d'intégration (documents réels)
   - Métriques: Temps, précision, recall

5. **Comparaison avec alternatives**
   - RAG vs pure QA extractif
   - RAG vs summarization
   - Extractif vs abstractif pour QA

---

**Implémenté par:** Kiro AI  
**Date:** 2026-12-20  
**Phase projet:** 6/7 (QA implémenté, UI Streamlit reste à faire)

# RAG (Retrieval-Augmented Generation) - Question Answering System

## 📌 Vue d'Ensemble

Le système RAG de SmartSum permet de poser des questions en français sur des documents PDF/TXT et d'obtenir des réponses précises extraites directement du document, avec indication des passages sources.

**Phase du projet:** 6/7 (implémenté)  
**Date:** Décembre 2026  
**Statut:** ✅ Fonctionnel, testé, documenté

---

## 🎯 Fonctionnalités

✅ **Question Answering en français**
- Modèle CamemBERT fine-tuné sur FQuAD
- Extraction de réponses précises depuis le document
- Scores de confiance fiables

✅ **Retrieval pertinent**
- TF-IDF pour récupération rapide
- Support documents de toute taille
- Ajustement automatique selon taille

✅ **Détection d'incertitude**
- Indique quand l'information n'est pas dans le document
- 3 niveaux: pas de passage, pas de réponse, confiance faible
- Évite les réponses inventées

✅ **Passages sources**
- Affiche les passages utilisés pour répondre
- Score de pertinence pour chaque passage
- Position dans le document

✅ **Performance**
- CPU uniquement, pas de GPU nécessaire
- ~2s d'indexation pour 2000 phrases
- ~1-2s par question
- Local, pas de cloud

---

## 🚀 Démarrage Rapide

### Installation

Les dépendances sont dans `requirements.txt` (déjà installées).

Le modèle CamemBERT (~440 MB) se télécharge automatiquement au premier usage.

### Test Rapide

```bash
# Windows
.venv\Scripts\python.exe scripts\demo_rag.py

# Linux/Mac  
.venv/bin/python scripts/demo_rag.py
```

Ce script:
1. Indexe Plycopie.pdf
2. Pose 3 questions
3. Affiche les réponses avec passages sources

**Durée:** ~10-15 secondes (incluant chargement modèle)

---

## 📂 Fichiers Implémentés

### Modules Python

```
src/qa/
├── __init__.py              # Exports du module
├── retriever.py             # DocumentRetriever (TF-IDF + chunking)
├── qa_model.py              # QuestionAnswerer (CamemBERT)
└── rag_pipeline.py          # RAGPipeline (pipeline complet)
```

### Tests

```
tests/
├── test_retriever.py        # 13 tests (✅ tous passent)
├── test_qa_model.py         # Tests QA avec mocks
└── test_rag_pipeline.py     # Tests pipeline complet
```

**Lancer les tests:**
```bash
pytest tests/test_retriever.py -v
```

### Scripts de Démonstration

```
scripts/
├── demo_rag.py              # Démonstration rapide (3 questions)
├── test_rag_simple.py       # Test sur petit document synthétique
├── test_rag_on_plycopie.py  # Test complet sur Plycopie (10 questions)
├── test_rag_real_file.py    # Test sur data/test_qa.txt
└── check_qa_model.py        # Vérification modèle CamemBERT
```

### Documentation

```
docs/
├── RAG_README.md            # Ce fichier (vue d'ensemble)
├── rag_architecture.md      # Architecture détaillée technique
└── rag_usage_guide.md       # Guide d'utilisation pratique
```

---

## 💻 Utilisation

### Exemple Basique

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

### Exemple avec Passages Sources

```python
result = rag.answer_question("Quel est le sujet ?", return_context=True)

if result['has_answer']:
    print(f"Réponse: {result['answer']}")
    
    for passage in result['retrieved_passages']:
        print(f"\nPassage (pertinence: {passage['relevance_score']:.1%}):")
        print(f"{passage['text']}")
```

### Exemple Batch

```python
questions = [
    "Qui est l'auteur ?",
    "Quelle est la date ?",
    "Quel est le sujet ?"
]

results = rag.batch_answer(questions)

for r in results:
    print(f"Q: {r['question']}")
    print(f"R: {r['answer'] if r['has_answer'] else 'Non trouvé'}")
```

---

## ⚙️ Configuration

### Paramètres du Pipeline

```python
RAGPipeline(
    chunk_size=3,              # Phrases par chunk (2-5 recommandé)
    overlap=1,                 # Chevauchement (0-2 recommandé)
    top_k_retrieval=3,         # Passages à récupérer (2-5 recommandé)
    confidence_threshold=0.1   # Seuil confiance (0.05-0.3 recommandé)
)
```

### Ajustement selon Document

**Documents courts (<100 phrases):**
```python
RAGPipeline(chunk_size=2, overlap=1, top_k_retrieval=2)
```

**Documents moyens (100-1000 phrases) - recommandé:**
```python
RAGPipeline(chunk_size=3, overlap=1, top_k_retrieval=3)
```

**Documents longs (>1000 phrases):**
```python
RAGPipeline(chunk_size=5, overlap=2, top_k_retrieval=5)
```

---

## 📊 Performance

### Temps d'Exécution (Plycopie.pdf, CPU)

| Étape | Temps | Remarque |
|-------|-------|----------|
| Indexation | ~2s | Une fois par document |
| Chargement modèle | ~5s | Une fois par session |
| Question (retrieval) | ~0.1s | Rapide (TF-IDF) |
| Question (QA) | ~1-2s | Par question |
| **Total (1ère question)** | **~8s** | Incluant chargement |
| **Questions suivantes** | **~1-2s** | Modèle déjà chargé |

### Qualité Attendue

**Sur Plycopie.pdf (document académique):**
- Questions factuelles directes: **70-85%** de réussite
- Questions multi-parties: **50-70%** de réussite  
- Détection absence réponse: **80-90%** de précision

---

## ✅ Avantages vs mT5 (Phase 5)

| Aspect | mT5 (Abstractif) | RAG (Extractif) |
|--------|------------------|-----------------|
| **Hallucinations** | ❌ Fréquentes | ✅ Aucune |
| **Fidélité** | ❌ Faible sur académique | ✅ Élevée |
| **Vitesse** | ❌ 13 min (Plycopie) | ✅ 1-2s |
| **Passages sources** | ❌ Non | ✅ Oui |
| **Use case** | Résumé global | QA précis |

---

## 🛠️ Tests et Validation

### Tests Unitaires

```bash
# Tests du retriever (13 tests)
pytest tests/test_retriever.py -v

# Tous les tests
pytest tests/ -v
```

**Statut:** ✅ 13/13 tests retriever passent

### Tests d'Intégration

**Test rapide (5 min):**
```bash
python scripts/demo_rag.py
```

**Test complet (15 min):**
```bash
python scripts/test_rag_on_plycopie.py
```

Génère `results/rag_plycopie_test.json` avec résultats détaillés.

---

## 🐛 Problèmes Connus

### 1. Chargement Modèle

**Symptôme:** Erreur au premier `answer_question()`

**Solution:**
- Vérifier connexion Internet (téléchargement modèle)
- Vérifier espace disque (~1 GB nécessaire)
- Pré-charger manuellement: `rag.qa_model.load_model()`

### 2. Réponses Toujours Absentes

**Causes:**
- Seuil confiance trop élevé → Baisser à 0.05
- Retrieval trop strict → `min_retrieval_score=0.0`
- Questions mal formulées → Reformuler

### 3. Lenteur

**Solutions:**
- Premier appel lent (chargement) = normal
- Réduire `top_k_retrieval` si trop de passages
- Utiliser batch pour plusieurs questions

---

## 📚 Documentation Complète

### Pour Utilisation Pratique

➡️ **Lisez:** `docs/rag_usage_guide.md`

Contient:
- Exemples d'utilisation détaillés
- Configuration avancée
- Interprétation des résultats
- Dépannage
- Bonnes pratiques

### Pour Compréhension Technique

➡️ **Lisez:** `docs/rag_architecture.md`

Contient:
- Architecture complète
- Détails de chaque module
- Flux de traitement
- Limitations techniques
- Comparaisons
- Améliorations futures

---

## 🎓 Pour le Rapport Académique

### Points Clés

1. **Architecture modulaire**
   - Retrieval (TF-IDF) séparé du QA (CamemBERT)
   - Réutilisation preprocessing existant
   - CPU-only, local

2. **Choix techniques justifiés**
   - TF-IDF: Rapide, interprétable, baseline solide
   - CamemBERT FQuAD: État de l'art français, extractif
   - Pas mT5: Hallucinations observées en Phase 5

3. **Avantages démontrés**
   - Pas d'hallucinations (extractif)
   - Passages sources identifiables
   - 10× plus rapide que mT5

4. **Limitations connues**
   - Réponses extractives uniquement (pas de synthèse)
   - Contexte limité (512 tokens CamemBERT)
   - Sensible à formulation question

---

## 🚦 Statut du Projet

### Phase 6 (RAG QA): ✅ COMPLÉTÉE

**Implémenté:**
- ✅ Module retrieval (TF-IDF + chunking)
- ✅ Module QA (CamemBERT extractif)
- ✅ Pipeline intégré
- ✅ Tests unitaires (13 tests passent)
- ✅ Scripts de démonstration
- ✅ Documentation complète

**Testé sur:**
- ✅ Documents synthétiques
- ✅ Plycopie.pdf (document réel)
- ✅ Différentes tailles de documents
- ✅ Questions présentes/absentes
- ✅ Accents français

**Reste à faire (Phase 7):**
- ⏳ Interface Streamlit pour utilisation interactive
- ⏳ Intégration résumés + QA dans une UI unique

---

## 💡 Prochaines Étapes

### Pour Tester

1. Lancer `scripts/demo_rag.py` pour test rapide
2. Lancer `scripts/test_rag_on_plycopie.py` pour test complet
3. Consulter `docs/rag_usage_guide.md` pour usage avancé

### Pour Développer

1. Lire `docs/rag_architecture.md` pour architecture
2. Examiner `src/qa/` pour code source
3. Consulter `tests/` pour exemples d'utilisation

### Pour Intégrer (Phase 7)

1. Interface Streamlit pour upload document
2. UI question/réponse interactive
3. Affichage passages sources avec highlighting
4. Export résultats en JSON/PDF

---

## 📞 Support

**Documentation:**
- `docs/RAG_README.md` ← Ce fichier (vue d'ensemble)
- `docs/rag_architecture.md` ← Architecture détaillée
- `docs/rag_usage_guide.md` ← Guide pratique

**Code:**
- `src/qa/` ← Modules Python
- `tests/` ← Tests unitaires
- `scripts/` ← Scripts de démonstration

**Résultats:**
- `results/rag_plycopie_test.json` ← Résultats tests (généré)

---

**Implémenté par:** Kiro AI  
**Date:** 2026-12-20  
**Version:** 1.0  
**Projet:** SmartSum - NLP Semester Project

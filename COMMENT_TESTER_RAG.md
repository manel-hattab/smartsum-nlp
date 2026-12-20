# Comment Tester le Système RAG

**Système:** RAG (Retrieval-Augmented Generation) Question Answering  
**Phase:** 6  
**Statut:** ✅ Implémenté

---

## 🎯 Objectif

Ce guide explique comment tester le système de Question Answering sur des documents français.

---

## ⚡ Test Rapide (5 minutes)

### Option 1: Démonstration Automatique

```bash
# 1. Ouvrir terminal dans le projet
cd c:\Users\Pc\Documents\stuff\kraya\5eme\NLP\SmartSum

# 2. Activer l'environnement virtuel
.venv\Scripts\activate

# 3. Lancer la démonstration
python scripts/demo_rag.py
```

**Ce que fait ce script:**
1. Charge Plycopie.pdf
2. Pose 3 questions
3. Affiche les réponses avec passages sources

**Durée:** ~10-15 secondes

---

### Option 2: Python Interactif

```bash
# 1. Activer l'environnement
.venv\Scripts\activate

# 2. Lancer Python
python
```

```python
# 3. Dans Python, taper:
from src.qa.rag_pipeline import RAGPipeline

# Créer le pipeline
rag = RAGPipeline()

# Indexer Plycopie.pdf
rag.index_document("data/Plycopie.pdf")
print("✓ Document indexé")

# Poser une question
result = rag.answer_question("Quel est le niveau concerné ?")

# Afficher la réponse
if result['has_answer']:
    print(f"Réponse: {result['answer']}")
    print(f"Confiance: {result['confidence']:.1%}")
else:
    print(f"Pas de réponse: {result['reason']}")

# Essayer d'autres questions
result = rag.answer_question("Quel est le module d'enseignement ?")
print(result['answer'] if result['has_answer'] else "Pas de réponse")

result = rag.answer_question("Quel est le volume horaire ?")
print(result['answer'] if result['has_answer'] else "Pas de réponse")
```

---

## 📝 Test avec Vos Propres Questions

### Méthode 1: Modifier demo_rag.py

1. Ouvrir `scripts/demo_rag.py`
2. Localiser la ligne `questions = [...]`
3. Modifier les questions:

```python
questions = [
    "Votre question 1 ?",
    "Votre question 2 ?",
    "Votre question 3 ?"
]
```

4. Sauvegarder et relancer:
```bash
python scripts/demo_rag.py
```

### Méthode 2: Créer Votre Propre Script

Créer `scripts/mes_questions.py`:

```python
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.qa.rag_pipeline import RAGPipeline

# Initialiser
rag = RAGPipeline()

# Indexer document
rag.index_document("data/Plycopie.pdf")

# Vos questions
mes_questions = [
    "Quelle est la première question ?",
    "Quelle est la deuxième question ?",
    # Ajoutez vos questions ici
]

# Poser les questions
for q in mes_questions:
    print(f"\nQ: {q}")
    result = rag.answer_question(q)
    
    if result['has_answer']:
        print(f"R: {result['answer']} ({result['confidence']:.0%})")
    else:
        print(f"R: Pas de réponse ({result['reason']})")
```

Lancer:
```bash
python scripts/mes_questions.py
```

---

## 📄 Test avec Votre Propre Document

### Si vous avez un fichier TXT:

```python
from src.qa.rag_pipeline import RAGPipeline

rag = RAGPipeline()

# Indexer votre document
rag.index_document("chemin/vers/votre/document.txt")

# Poser des questions
result = rag.answer_question("Votre question ?")
print(result['answer'] if result['has_answer'] else "Pas de réponse")
```

### Si vous avez un fichier PDF:

```python
# Exactement pareil, le système détecte automatiquement le format
rag.index_document("chemin/vers/votre/document.pdf")
```

---

## 🧪 Tests Complets

### Test 1: Tests Unitaires

Vérifie que les modules fonctionnent individuellement:

```bash
# Test du retriever (passage très rapide)
pytest tests/test_retriever.py -v

# Résultat attendu: 13/13 tests passés
```

### Test 2: Test Simple (Document Synthétique)

```bash
python scripts/test_rag_simple.py
```

**Ce que fait ce script:**
- Crée un petit document sur un chat nommé Whiskers
- Pose 8 questions (réponses présentes et absentes)
- Vérifie que le système fonctionne end-to-end

**Durée:** ~2 minutes

### Test 3: Test Complet sur Plycopie.pdf

```bash
python scripts/test_rag_on_plycopie.py
```

**Ce que fait ce script:**
- Indexe Plycopie.pdf
- Pose 10 questions variées
- Mesure les temps de traitement
- Génère un rapport JSON

**Durée:** ~15 minutes (incluant chargement modèle)

**Sortie:** `results/rag_plycopie_test.json`

---

## 📊 Interpréter les Résultats

### Format de Réponse

```python
{
    "question": "Votre question ?",
    "answer": "La réponse extraite" ou None,
    "confidence": 0.95,  # 0.0 à 1.0
    "has_answer": True ou False,
    "reason": None ou "Raison si pas de réponse",
    
    "retrieved_passages": [
        {
            "text": "Le passage source...",
            "relevance_score": 0.85,  # Pertinence du passage
            "sentence_range": "10-12"  # Position dans le document
        }
    ]
}
```

### Scores de Confiance

**Confidence (QA):**
- **0.8 - 1.0:** Très fiable ✅
- **0.5 - 0.8:** Fiable ✅
- **0.2 - 0.5:** Incertain ⚠️
- **0.0 - 0.2:** Peu fiable ❌

**Relevance Score (Retrieval):**
- **0.5 - 1.0:** Très pertinent ✅
- **0.3 - 0.5:** Pertinent ✅
- **0.1 - 0.3:** Peu pertinent ⚠️

### Raisons d'Absence de Réponse

1. **"Aucun passage pertinent trouvé"**
   - Le sujet n'est pas dans le document
   - Essayez de reformuler la question

2. **"Pas de réponse trouvée dans les passages pertinents"**
   - Le sujet est présent mais pas la réponse exacte
   - Le modèle ne peut pas extraire une réponse claire

3. **"Confiance insuffisante"**
   - Une réponse existe mais avec un score faible
   - Consultez `result['answer']` quand même

---

## ⚙️ Ajuster les Paramètres

### Pour Questions Plus Larges

```python
rag = RAGPipeline(
    chunk_size=5,          # Plus de phrases par chunk
    top_k_retrieval=5      # Plus de passages récupérés
)
```

### Pour Questions Très Précises

```python
rag = RAGPipeline(
    chunk_size=2,          # Moins de phrases par chunk
    top_k_retrieval=2      # Moins de passages
)
```

### Pour Accepter Plus de Réponses

```python
rag = RAGPipeline(
    confidence_threshold=0.05  # Seuil plus bas
)
```

### Pour Plus de Précision

```python
rag = RAGPipeline(
    confidence_threshold=0.3  # Seuil plus élevé
)
```

---

## 🐛 Dépannage

### Problème: "Module not found"

**Solution:**
```bash
# Vérifier que l'environnement est activé
.venv\Scripts\activate

# Vérifier que vous êtes dans le bon dossier
cd c:\Users\Pc\Documents\stuff\kraya\5eme\NLP\SmartSum
```

### Problème: Modèle ne se charge pas

**Solutions:**
1. Vérifier connexion Internet (téléchargement ~440 MB)
2. Vérifier espace disque (~1 GB nécessaire)
3. Essayer de pré-charger:
```python
rag.qa_model.load_model()
```

### Problème: Toujours "Pas de réponse"

**Solutions:**
1. Baisser le seuil:
```python
rag = RAGPipeline(confidence_threshold=0.05)
```

2. Augmenter les passages:
```python
rag = RAGPipeline(top_k_retrieval=5)
```

3. Vérifier que la question correspond au contenu:
```python
# Voir ce qui a été récupéré
result = rag.answer_question("Question ?", return_context=True)
for passage in result['retrieved_passages']:
    print(passage['text'])
```

### Problème: Réponses Incorrectes

**Vérifier les passages sources:**
```python
result = rag.answer_question("Question ?", return_context=True)

print(f"Réponse: {result['answer']}")
print(f"Confiance: {result['confidence']:.1%}")

print("\nPassages utilisés:")
for i, p in enumerate(result['retrieved_passages'], 1):
    print(f"{i}. (Pertinence: {p['relevance_score']:.1%})")
    print(f"   {p['text'][:200]}...")
```

---

## 📚 Documentation Complète

**Pour plus d'informations:**

1. **Vue d'ensemble:** `docs/RAG_README.md`
2. **Architecture détaillée:** `docs/rag_architecture.md`
3. **Guide d'utilisation:** `docs/rag_usage_guide.md`
4. **Résumé Phase 6:** `docs/PHASE6_SUMMARY.md`

---

## ✅ Checklist de Test

Avant de considérer que le système fonctionne, vérifiez:

- [ ] `python scripts/demo_rag.py` s'exécute sans erreur
- [ ] Au moins une question retourne une réponse
- [ ] Les passages sources sont affichés
- [ ] Le système détecte correctement l'absence d'information
- [ ] `pytest tests/test_retriever.py` passe (13/13 tests)

Si tous ces points sont validés, le système RAG fonctionne correctement ! ✅

---

## 🎯 Questions de Test Suggérées pour Plycopie.pdf

**Questions avec réponse (doivent marcher):**
1. "Quel est le niveau concerné ?"
2. "Quel est le module d'enseignement ?"
3. "Quel est le volume horaire ?"
4. "Quelles sont les modalités d'évaluation ?"

**Questions sans réponse (doivent dire "Pas de réponse"):**
1. "Quel est le nom de l'enseignant ?"
2. "Quelle est la date de l'examen ?"
3. "Combien d'étudiants dans la classe ?"

---

**Bonne chance avec vos tests ! 🚀**

**Support:** Consultez la documentation dans `docs/` pour plus de détails.

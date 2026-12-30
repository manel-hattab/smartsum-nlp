# 📄 SmartSum

**Résumé automatique et Question Answering pour documents français**

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-40%2B%20passing-brightgreen.svg)]()
[![License](https://img.shields.io/badge/license-Academic-lightgrey.svg)]()

SmartSum est un système complet de NLP intégrant résumés extractifs, résumé abstractif (BARThez), Question Answering (RAG), et interface web Streamlit.

**🚀 [Lancer l'application](#-lancement-rapide) • 📖 [Architecture](#-architecture) • 🧪 [Tests](#-tests)**

---

## ✨ Fonctionnalités

### 📝 Résumés Automatiques

- **Lead-3** : Premières phrases (baseline rapide)
- **TF-IDF** : Sélection par importance des termes
- **TextRank** : Algorithme basé sur graphe (recommandé)
- **BARThez** : Résumé abstractif français avec reformulation

**Documents longs supportés** via chunking intelligent

### ❓ Question Answering

- **RAG Pipeline** : Retrieval (TF-IDF) + QA (CamemBERT)
- Réponses extraites du document complet
- Passages sources avec scores de pertinence
- Détection d'incertitude (3 niveaux)
- **Pas d'hallucinations** (extractif)

### 🌐 Interface Web

- Upload PDF/TXT
- Génération de résumés interactive
- QA conversationnel
- Comparaison des méthodes côte à côte
- Statistiques et métriques

---

## 🚀 Lancement Rapide

### Installation

```bash
# 1. Cloner le projet
git clone <url>
cd SmartSum

# 2. Créer environnement virtuel
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate

# 3. Installer dépendances
pip install -r requirements.txt

# 4. Télécharger modèle Spacy
python -m spacy download fr_core_news_md
```

### Lancer l'Application

**Windows :**
```bash
run_smartsum.bat
```

**Linux/Mac :**
```bash
chmod +x run_smartsum.sh
./run_smartsum.sh
```

**Manuel :**
```bash
streamlit run app/smartsum_app.py
```

**Accès :** http://localhost:8501

---

## 📊 Résultats

### Résumés Extractifs (1,086 articles XL-Sum)

| Méthode | ROUGE-1 | ROUGE-2 | ROUGE-L | Vitesse |
|---------|---------|---------|---------|---------|
| Lead-3 | 0.216 | 0.071 | 0.169 | ⚡ Très rapide |
| TF-IDF | 0.223 | 0.075 | 0.172 | ⚡ Rapide |
| **TextRank** | **0.229** | **0.077** | **0.175** | ⚡ Rapide |

### Résumé Abstractif (BARThez)

| Méthode | Type | Performance | Vitesse |
|---------|------|-------------|---------|
| BARThez | Abstractif | Reformulation fluide | 🐢 10-30s |

**Avantages :** 
- Modèle français natif (moussaKam/barthez-orangesum-abstract)
- Pas d'hallucinations majeures
- Compatible CPU

### Question Answering (Plycopie.pdf, 2,134 phrases)

| Métrique | Valeur |
|----------|--------|
| **Indexation** | ~2s |
| **Temps/question** | 1-2s |
| **Précision (factuelles)** | 70-85% |
| **Hallucinations** | 0% ✅ |

---

## 🏗️ Architecture

```
SmartSum/
├── app/
│   └── smartsum_app.py          # Interface Streamlit
├── src/
│   ├── preprocessing/           # Extraction, nettoyage, segmentation
│   ├── summarization/           # Extractifs + mT5
│   ├── qa/                      # RAG Pipeline (retriever + QA)
│   └── evaluation/              # Métriques ROUGE
├── tests/                       # 40+ tests automatisés
├── scripts/                     # Évaluation, démo, utilitaires
├── docs/                        # Documentation complète
├── data/                        # Documents de test
└── results/                     # Résultats évaluations
```

---

## 📖 Documentation

### Guides Utilisateur

- 🚀 **[Guide Interface Streamlit](docs/STREAMLIT_GUIDE.md)** - Utilisation de l'application
- 📦 **[Guide Déploiement](docs/DEPLOYMENT.md)** - Installation et configuration
- ❓ **[Guide Test RAG](COMMENT_TESTER_RAG.md)** - Tester le Question Answering

### Documentation Technique

- 🏗️ **[Architecture RAG](docs/rag_architecture.md)** - Architecture détaillée du système QA
- 💻 **[API RAG](docs/rag_usage_guide.md)** - Utilisation programmatique
- 📊 **[Projet Complet](docs/PROJET_COMPLET.md)** - Vue d'ensemble du projet

### Documentation Scientifique

- 📈 **[Résultats Expérimentaux](docs/experiments.md)** - Évaluations complètes
- 🔬 **[Comparaison Extractifs](docs/extractive_methods_comparison.md)** - Lead-3, TF-IDF, TextRank
- 📉 **[Diagnostic mT5](docs/quality_analysis_diagnostic.md)** - Analyse problèmes mT5
- 📚 **[Dataset XL-Sum](docs/data_card.md)** - Description du dataset

---

## 🧪 Tests

### Lancer les Tests

```bash
# Tous les tests
pytest tests/ -v

# Tests par module
pytest tests/test_retriever.py -v      # Retriever (13 tests)
pytest tests/test_extractive.py -v     # Extractifs (12 tests)
pytest tests/test_pipeline.py -v       # Pipeline (10 tests)
```

**Statut :** ✅ 40+ tests passants

### Tests d'Intégration

```bash
# Test RAG rapide
python scripts/demo_rag.py

# Test complet sur Plycopie.pdf
python scripts/test_rag_on_plycopie.py

# Vérifier imports Streamlit
python scripts/test_streamlit_imports.py
```

---

## 🛠️ Technologies

### NLP & ML

- **Spacy** 3.7.2 - Tokenization, segmentation
- **Transformers** 4.57.3 - mT5, CamemBERT
- **PyTorch** 2.16.0 - Backend modèles
- **Scikit-learn** 1.3.2 - TF-IDF, clustering
- **NetworkX** 3.2.1 - TextRank (algorithme graphe)

### Interface & Utilitaires

- **Streamlit** 1.29.0 - Interface web
- **PyMuPDF** 1.23.8 - Extraction PDF
- **Pandas** 2.1.4 - Manipulation données
- **Datasets** 2.19.2 - XL-Sum

### Modèles

- **fr_core_news_md** (Spacy) - 44 MB
- **BARThez-OrangeSum** - ~600 MB
- **CamemBERT-FQuAD** - 440 MB

---

## 📈 Performances

### Temps d'Exécution (Plycopie.pdf, 2,134 phrases, CPU)

| Opération | Temps |
|-----------|-------|
| Prétraitement | ~1s |
| Lead-3 / TF-IDF / TextRank | < 1s |
| BARThez | 10-30s |
| Indexation RAG | ~2s |
| Question RAG | 1-2s |

### Mémoire

- **Base (sans modèles)** : ~200 MB
- **Avec BARThez chargé** : ~1 GB
- **Avec BARThez + CamemBERT** : ~1.5 GB

**Minimum recommandé :** 4 GB RAM

---

## 🎓 Projet Académique

**Institution :** Université d'Algérie  
**Niveau :** 3ème année Licence - Français  
**Date :** Décembre 2026

### Phases du Projet

1. ✅ **Preprocessing** - Extraction PDF/TXT, nettoyage, segmentation
2. ✅ **Extractifs** - Lead-3, TF-IDF, TextRank
3. ✅ **Évaluation Extractifs** - 1,086 articles XL-Sum
4. ✅ **Abstractif BARThez** - Reformulation française
5. ✅ **RAG Question Answering** - TF-IDF Retrieval + CamemBERT QA
6. ✅ **Interface Streamlit** - Application web complète
7. ✅ **Optimisations** - Chargement asynchrone, gestion mémoire

### Contributions Techniques

- **Architecture RAG complète** : TF-IDF chunking + CamemBERT isolé (subprocess)
- **Gestion mémoire optimisée** : QA worker séparé, chargement asynchrone
- **Migration mT5 → BARThez** : Modèle français natif, moins d'hallucinations
- **Interface Streamlit robuste** : Gestion erreurs, feedback utilisateur clair
- **40+ tests automatisés** : Coverage complète des modules
- **Résolution bugs complexes** : Timeout lazy loading, incompatibilités PyTorch

---

## 🚧 Limitations

**Techniques :**
- BARThez peut reformuler de manière conservatrice
- RAG limité à réponses extractives courtes
- Français uniquement
- CPU peut être lent pour BARThez (10-30s)
- Premier chargement QA lent (20-60s, téléchargement modèle)

**Fonctionnelles :**
- Pas d'authentification
- Pas d'historique persistant
- Pas de multi-documents simultanés

---

## 🔮 Travaux Futurs

**Court terme :**
- Export PDF/Word
- Cache persistant
- Highlighting passages sources

**Moyen terme :**
- Export résumés (PDF, DOCX)
- Highlighting passages sources dans PDF
- QA multi-passages avec fusion réponses
- Cache persistant (Redis)

**Long terme :**
- Fine-tuning BARThez sur corpus académique français
- RAG hybride (extractif + abstractif)
- Support multilingue (anglais, arabe)
- Modèles distillés pour mobile

---

## 📞 Support

**Documentation complète :** Dossier `docs/`

**Tests :** 
```bash
pytest tests/ -v
```

**Issues :** Consulter les guides de dépannage dans la documentation

---

## 📄 Licence

Projet académique - Université d'Algérie  
Code source disponible pour usage éducatif

---

## ✨ Remerciements

- **Datasets :** XL-Sum (csebuetnlp)
- **Modèles :** Hugging Face (mT5, CamemBERT)
- **Librairies :** Spacy, Transformers, Scikit-learn, Streamlit

---

<div align="center">

**📄 SmartSum - Résumé & QA pour Documents Français**

Projet NLP Complet • 3ème année Licence • 2026

[Documentation](docs/) • [Tests](tests/) • [Application](app/)

</div>

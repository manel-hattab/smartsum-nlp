# SmartSum - AI Document Summarizer

Application web de résumé automatique de documents en français avec système de questions-réponses.

## Description

SmartSum génère des résumés concis de documents PDF et TXT en français en utilisant deux approches :
- **Résumé extractif** : Sélection des phrases importantes (TF-IDF, TextRank)
- **Résumé abstractif** : Reformulation avec modèles préentraînés (BARThez/mT5)

Après génération du résumé, un système de questions-réponses permet d'interroger le document original.

## Fonctionnalités

- ✅ Import de documents PDF et TXT
- ✅ Extraction et nettoyage du texte
- ✅ Génération de résumés extractifs (Lead-3, TF-IDF, TextRank)
- ✅ Génération de résumés abstractifs (BARThez/mT5)
- ✅ Comparaison côte à côte des résumés
- ✅ Système de questions-réponses avec détection des limites
- ✅ Interface web interactive (Streamlit)

## Installation

### Prérequis

- Python 3.11
- Git
- VS Code (recommandé)

### Configuration

1. Cloner le dépôt :
```bash
git clone <votre-repo-url>
cd SmartSum
```

2. Créer l'environnement virtuel :
```bash
python -m venv .venv
```

3. Activer l'environnement virtuel :
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

4. Installer les dépendances :
```bash
pip install -r requirements.txt
```

5. Télécharger le modèle spaCy français :
```bash
python -m spacy download fr_core_news_md
```

## Structure du projet

```
SmartSum/
├── .venv/              # Environnement virtuel
├── src/                # Code source principal
│   ├── extraction/     # Extraction et nettoyage de texte
│   ├── summarization/  # Méthodes de résumé
│   ├── qa/            # Système de questions-réponses
│   └── utils/         # Utilitaires
├── app/                # Interface Streamlit
├── data/               # Données (ignoré par git)
├── docs/               # Documentation
├── results/            # Résultats des évaluations
├── scripts/            # Scripts utilitaires
├── tests/              # Tests automatiques
├── notebooks/          # Notebooks Jupyter
├── reports/            # Rapports finaux
├── .gitignore
├── requirements.txt
└── README.md
```

## Usage

### Lancer l'application web

```bash
streamlit run app/main.py
```

### Exécuter les tests

```bash
pytest tests/
```

### Évaluation sur corpus

```bash
python scripts/evaluate.py --corpus data/xl_sum --output results/
```

## Évaluation

Le système est évalué avec :
- **Métriques automatiques** : ROUGE-1, ROUGE-2, ROUGE-L
- **Évaluation humaine** : Fidélité, couverture, lisibilité (échelle 1-5)
- **Analyse d'erreurs** : Catégorisation et causes des erreurs

## Corpus de données

- **Entraînement/Test** : XL-Sum (français)
- **Démonstration** : Cours universitaires réels (PDF)

## Technologies

- **Extraction** : PyMuPDF
- **NLP** : spaCy, scikit-learn, networkx
- **Modèles** : BARThez, mT5, CamemBERT
- **Interface** : Streamlit
- **Évaluation** : rouge-score

## Limites connues

- Pas de support pour les PDF scannés (OCR non implémenté)
- Performance optimale avec documents < 50 pages
- Modèles abstractifs nécessitent plus de ressources

## Licence

[À définir]

## Auteurs

[Votre nom]

## Reproductibilité

- Python : 3.11.9
- Graines aléatoires : 42
- Versions des bibliothèques : voir requirements.txt

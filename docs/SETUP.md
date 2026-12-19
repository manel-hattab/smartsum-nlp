# Guide d'installation - SmartSum

## État de l'installation

✅ **Environnement créé avec succès !**

## Ce qui a été fait

### 1. Structure du projet
```
SmartSum/
├── .venv/              # Environnement virtuel Python 3.11.9
├── src/                # Code source principal
├── app/                # Application Streamlit
├── data/               # Données (ignoré par git)
├── docs/               # Documentation
├── results/            # Résultats des évaluations
├── scripts/            # Scripts utilitaires
├── tests/              # Tests automatiques
├── notebooks/          # Notebooks Jupyter
├── reports/            # Rapports finaux
├── .gitignore          # Fichiers à ignorer par Git
├── requirements.txt    # Dépendances Python
└── README.md          # Documentation principale
```

### 2. Dépendances installées

| Package | Version | Statut |
|---------|---------|--------|
| PyMuPDF | 1.23.8 | ✅ Installé |
| spaCy | 3.7.2 | ✅ Installé |
| scikit-learn | 1.3.2 | ✅ Installé |
| NetworkX | 3.2.1 | ✅ Installé |
| Pandas | 2.1.4 | ✅ Installé |
| NumPy | 1.26.2 | ✅ Installé |
| SciPy | 1.11.4 | ✅ Installé |
| Streamlit | 1.29.0 | ✅ Installé |
| ROUGE Score | 0.1.2 | ✅ Installé |
| tqdm | 4.66.1 | ✅ Installé |
| pytest | 7.4.3 | ✅ Installé |

### 3. Modèle spaCy français

⚠️ **À installer** : Le modèle français n'est pas encore téléchargé.

**Pour l'installer**, activez l'environnement virtuel et exécutez :
```bash
.venv\Scripts\activate
python -m spacy download fr_core_news_md
```

## Prochaines étapes

### Phase 1 : Terminer la configuration ✅
- [x] Créer environnement virtuel
- [x] Installer dépendances de base
- [ ] **Télécharger modèle spaCy français**
- [ ] Initialiser dépôt Git
- [ ] Faire le premier commit

### Phase 2 : Données et protocole (Jalon 3)
- [ ] Télécharger corpus XL-Sum français
- [ ] Explorer les données
- [ ] Créer data_card.md
- [ ] Implémenter baseline Lead-3
- [ ] Calculer ROUGE

### Phase 3 : Extraction de texte
- [ ] Fonction `load_document()`
- [ ] Fonction `clean_text()`
- [ ] Fonction `split_sentences()`
- [ ] Tests unitaires

## Commandes utiles

### Activer l'environnement virtuel
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### Tester l'environnement
```bash
python scripts/test_environment.py
```

### Installer le modèle spaCy français
```bash
python -m spacy download fr_core_news_md
```

### Désactiver l'environnement virtuel
```bash
deactivate
```

## Initialisation Git (à faire)

```bash
# Initialiser le dépôt
git init

# Configurer l'email noreply GitHub
git config user.email "your-username@users.noreply.github.com"
git config user.name "Your Name"

# Premier commit
git add .gitignore README.md requirements.txt docs/ scripts/
git commit -m "Initial commit: project structure and configuration"

# Créer le dépôt sur GitHub et lier
git remote add origin https://github.com/your-username/SmartSum.git
git branch -M main
git push -u origin main
```

## Dépannage

### Problème : Module spaCy non trouvé
**Solution** : Installer le modèle français
```bash
python -m spacy download fr_core_news_md
```

### Problème : Erreur d'importation scikit-learn
**Solution** : Réinstaller avec les bonnes versions de numpy et scipy
```bash
pip install numpy==1.26.2 scipy==1.11.4 scikit-learn==1.3.2
```

### Problème : Streamlit ne démarre pas
**Solution** : Vérifier que numpy est à la bonne version
```bash
pip install numpy==1.26.2 --force-reinstall
```

## Ressources

- [Documentation spaCy](https://spacy.io/)
- [Documentation Streamlit](https://docs.streamlit.io/)
- [Corpus XL-Sum](https://huggingface.co/datasets/csebuetnlp/xlsum)
- [ROUGE Metric](https://github.com/google-research/google-research/tree/master/rouge)

---

**Date de création** : 19 décembre 2026  
**Python** : 3.11.9  
**Auteur** : SmartSum Team

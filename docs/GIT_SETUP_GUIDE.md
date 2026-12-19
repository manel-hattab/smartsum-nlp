# Guide de configuration Git pour SmartSum

## Corrections à apporter AVANT le premier commit

### 1. Retirer le PDF du staging (fichier volumineux)

```bash
git rm --cached NLP_Semester_Project_Cahier_des_Charges_FR.pdf
```

### 2. Ajouter la modification du .gitignore

```bash
git add .gitignore
```

### 3. (Optionnel) Configurer l'email noreply GitHub

Si vous voulez masquer votre email personnel sur GitHub :

```bash
# Remplacez 'manel-hattab' par votre username GitHub
git config user.email "manel-hattab@users.noreply.github.com"
```

Ou gardez votre email actuel : `manel.hattab@polytechnicien.tn`

### 4. Faire le premier commit

```bash
git commit -m "Initial commit: project structure and environment setup

- Added project structure (src/, app/, data/, docs/, etc.)
- Created requirements.txt with pinned dependencies
- Configured .gitignore for Python, ML models, and data
- Added installation and testing scripts
- Created comprehensive README and SETUP documentation"
```

### 5. Créer le dépôt sur GitHub

1. Allez sur https://github.com/new
2. Nom du dépôt : `SmartSum` (ou `NLP-SmartSum`)
3. Description : "AI Document Summarizer - French NLP project"
4. **Cochez "Private"** si vous ne voulez pas que ce soit public
5. **NE PAS** initialiser avec README, .gitignore ou licence
6. Cliquez sur "Create repository"

### 6. Lier votre dépôt local à GitHub

```bash
# Remplacez 'manel-hattab' par votre username GitHub
git remote add origin https://github.com/manel-hattab/SmartSum.git

# Vérifier que le remote est bien ajouté
git remote -v
```

### 7. Pousser sur GitHub

```bash
# Première fois
git push -u origin main

# Les fois suivantes
git push
```

## Vérifications avant de pousser

✅ **Ce qui DOIT être poussé** :
- README.md
- requirements.txt
- .gitignore
- scripts/ (install_dependencies.ps1, test_environment.py)
- docs/ (SETUP.md)
- src/__init__.py
- Fichiers .gitkeep dans les dossiers vides

❌ **Ce qui NE DOIT PAS être poussé** :
- .venv/ (environnement virtuel)
- NLP_Semester_Project_Cahier_des_Charges_FR.pdf (fichier volumineux)
- data/* (données potentiellement sensibles/volumineuses)
- __pycache__/
- *.pyc

## Commandes pour vérifier

```bash
# Voir l'état des fichiers
git status

# Voir ce qui va être commité
git diff --cached

# Voir les fichiers ignorés
git status --ignored
```

## En cas d'erreur

### Si vous avez déjà commité le PDF par erreur

```bash
# Supprimer le fichier du dernier commit
git rm --cached NLP_Semester_Project_Cahier_des_Charges_FR.pdf
git commit --amend -m "Initial commit: project structure and environment setup"
```

### Si vous avez déjà poussé

```bash
# Option 1: Supprimer le fichier du historique (ATTENTION: réécrit l'historique)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch NLP_Semester_Project_Cahier_des_Charges_FR.pdf" \
  --prune-empty --tag-name-filter cat -- --all

git push origin --force --all
```

## Bonnes pratiques

1. **Commits fréquents** : Commitez régulièrement avec des messages clairs
2. **Messages descriptifs** : Utilisez le format "Type: Description"
   - `feat:` Nouvelle fonctionnalité
   - `fix:` Correction de bug
   - `docs:` Documentation
   - `refactor:` Refactorisation
   - `test:` Ajout de tests

3. **Branches** : Pour des fonctionnalités importantes, créez des branches
   ```bash
   git checkout -b feature/text-extraction
   ```

4. **Ne JAMAIS commitez** :
   - Mots de passe ou clés API
   - Données personnelles
   - Gros fichiers (> 50 MB)
   - Environnements virtuels

## Résumé des commandes pour démarrer

```bash
# 1. Retirer le PDF
git rm --cached NLP_Semester_Project_Cahier_des_Charges_FR.pdf

# 2. Ajouter .gitignore modifié
git add .gitignore

# 3. Premier commit
git commit -m "Initial commit: project structure and environment setup"

# 4. Créer le dépôt sur GitHub (via l'interface web)

# 5. Lier et pousser
git remote add origin https://github.com/YOUR-USERNAME/SmartSum.git
git push -u origin main
```

---

**Note** : Remplacez `YOUR-USERNAME` par votre username GitHub réel.

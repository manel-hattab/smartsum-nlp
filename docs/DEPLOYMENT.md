# Guide de Déploiement - SmartSum

**Application :** Interface Streamlit SmartSum  
**Version :** 1.0  
**Date :** 2026-12-20

---

## 🎯 Prérequis

### Système

- **OS :** Windows 10/11, Linux, macOS
- **Python :** 3.11.x
- **RAM :** 4 GB minimum, 8 GB recommandé
- **Disque :** 2 GB d'espace libre
- **Connexion Internet :** Pour le premier lancement (téléchargement modèles)

### Logiciels

- Python 3.11
- pip (gestionnaire de paquets Python)
- Git (optionnel, pour clonage)

---

## 📦 Installation

### 1. Obtenir le Projet

**Option A : Depuis Git**
```bash
git clone <url-du-repo>
cd SmartSum
```

**Option B : Archive ZIP**
```bash
unzip SmartSum.zip
cd SmartSum
```

### 2. Créer l'Environnement Virtuel

**Windows :**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux/Mac :**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Installer les Dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Durée :** 5-10 minutes selon connexion

**Dépendances principales :**
- streamlit
- torch (CPU version)
- transformers
- scikit-learn
- spacy
- PyMuPDF

### 4. Télécharger le Modèle Spacy

```bash
python -m spacy download fr_core_news_md
```

**Ou (si l'URL dans requirements.txt fonctionne) :**
```bash
pip install https://github.com/explosion/spacy-models/releases/download/fr_core_news_md-3.7.0/fr_core_news_md-3.7.0-py3-none-any.whl
```

---

## 🚀 Lancement

### Méthode 1 : Script de Lancement (Recommandé)

**Windows :**
```bash
run_smartsum.bat
```

**Linux/Mac :**
```bash
chmod +x run_smartsum.sh
./run_smartsum.sh
```

### Méthode 2 : Ligne de Commande

**Windows :**
```bash
cd c:\Users\Pc\Documents\stuff\kraya\5eme\NLP\SmartSum
.venv\Scripts\activate
streamlit run app/smartsum_app.py
```

**Linux/Mac :**
```bash
cd /path/to/SmartSum
source .venv/bin/activate
streamlit run app/smartsum_app.py
```

### Méthode 3 : Avec Options Streamlit

```bash
streamlit run app/smartsum_app.py --server.port 8501 --server.address localhost
```

**Options utiles :**
- `--server.port 8501` : Port (défaut 8501)
- `--server.address localhost` : Adresse (localhost ou 0.0.0.0)
- `--server.maxUploadSize 200` : Taille max upload en MB
- `--theme.base light` : Thème clair/sombre

---

## 🌐 Accès à l'Application

### Local (Standard)

**URL :** `http://localhost:8501`

**Automatique :**
- L'application s'ouvre automatiquement dans le navigateur
- Si non : Ouvrir manuellement l'URL ci-dessus

### Réseau Local

**Pour accès depuis autres machines du réseau :**

1. Trouver l'IP locale :
   ```bash
   # Windows
   ipconfig
   
   # Linux/Mac
   ifconfig
   ```

2. Lancer avec :
   ```bash
   streamlit run app/smartsum_app.py --server.address 0.0.0.0
   ```

3. Accès depuis autre machine :
   ```
   http://<ip-locale>:8501
   ```

**Exemple :** `http://192.168.1.100:8501`

---

## 🔧 Configuration

### Fichier de Configuration Streamlit

Créer `.streamlit/config.toml` (optionnel) :

```toml
[server]
port = 8501
address = "localhost"
maxUploadSize = 200
enableXsrfProtection = true

[browser]
gatherUsageStats = false
serverAddress = "localhost"
serverPort = 8501

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

### Variables d'Environnement

**Pour éviter warnings :**
```bash
# Windows
set PYTHONIOENCODING=utf-8
set TOKENIZERS_PARALLELISM=false

# Linux/Mac
export PYTHONIOENCODING=utf-8
export TOKENIZERS_PARALLELISM=false
```

**Pour logs Streamlit :**
```bash
set STREAMLIT_SERVER_HEADLESS=true
```

---

## 📊 Premier Lancement

### Que se Passe-t-il ?

1. **Lancement Streamlit** (~2s)
2. **Chargement application** (~1s)
3. **Interface prête** ✅

### Au Premier Upload de Document

1. **Prétraitement document** (~1-3s)
2. **Affichage informations** ✅

### Au Premier Résumé mT5

1. **Téléchargement modèle** (~440 MB, une seule fois)
2. **Chargement en mémoire** (~5-10s)
3. **Génération résumé** (selon longueur)
4. **Cache pour prochaines fois** ✅

### À la Première Question QA

1. **Téléchargement CamemBERT** (~440 MB, une seule fois)
2. **Indexation document** (~2s)
3. **Chargement modèle QA** (~5s)
4. **Réponse** (~1-2s)
5. **Cache pour prochaines fois** ✅

**Total premier lancement complet :** ~1-2 minutes (avec téléchargements)  
**Lancements suivants :** ~10 secondes (modèles en cache)

---

## 🧪 Vérification de l'Installation

### Test Rapide

```bash
# 1. Activer environnement
.venv\Scripts\activate

# 2. Tester imports
python -c "import streamlit; import torch; import transformers; print('✓ OK')"

# 3. Lancer application
streamlit run app/smartsum_app.py
```

**Résultat attendu :**
- Pas d'erreur d'import
- Application s'ouvre dans navigateur
- Interface visible

### Tests Unitaires

```bash
# Test preprocessing
pytest tests/test_pipeline.py -v

# Test retriever
pytest tests/test_retriever.py -v

# Tous les tests
pytest tests/ -v
```

**Résultat attendu :** Tous les tests passent

---

## 🐛 Dépannage

### Erreur : "Module not found"

**Solution :**
```bash
pip install -r requirements.txt --force-reinstall
```

### Erreur : "No module named 'fr_core_news_md'"

**Solution :**
```bash
python -m spacy download fr_core_news_md
```

### Erreur : "Port 8501 already in use"

**Solution 1 : Changer de port**
```bash
streamlit run app/smartsum_app.py --server.port 8502
```

**Solution 2 : Tuer le processus**
```bash
# Windows
taskkill /F /IM streamlit.exe

# Linux/Mac
pkill streamlit
```

### Erreur : Mémoire insuffisante

**Solutions :**
1. Fermer autres applications
2. Augmenter mémoire virtuelle (Windows)
3. Utiliser machine avec plus de RAM

### Application très lente

**Causes possibles :**
1. Premier chargement modèles (normal)
2. Document très long (>2000 phrases)
3. mT5 sur document long (prévu)

**Solutions :**
1. Attendre le cache des modèles
2. Utiliser extractifs pour vitesse
3. Patienter pour mT5

---

## 🔄 Mise à Jour

### Mettre à Jour les Dépendances

```bash
.venv\Scripts\activate
pip install --upgrade -r requirements.txt
```

### Mettre à Jour Streamlit

```bash
pip install --upgrade streamlit
```

### Vider le Cache Streamlit

```bash
streamlit cache clear
```

**Ou dans l'interface :**
- Menu hamburger (☰) → "Clear cache"

---

## 🏢 Déploiement Production (Optionnel)

### Option 1 : Streamlit Cloud (Gratuit)

1. Push code sur GitHub
2. Créer compte sur https://streamlit.io/cloud
3. Connecter repo GitHub
4. Déployer

**Avantages :**
- Gratuit pour usage public
- Automatique
- Facile

**Inconvénients :**
- Public (pas de documents privés)
- Limitations ressources

### Option 2 : Serveur Dédié

**Avec systemd (Linux) :**

Créer `/etc/systemd/system/smartsum.service` :

```ini
[Unit]
Description=SmartSum Streamlit App
After=network.target

[Service]
Type=simple
User=votre-user
WorkingDirectory=/path/to/SmartSum
Environment="PATH=/path/to/SmartSum/.venv/bin"
ExecStart=/path/to/SmartSum/.venv/bin/streamlit run app/smartsum_app.py

[Install]
WantedBy=multi-user.target
```

**Lancer :**
```bash
sudo systemctl start smartsum
sudo systemctl enable smartsum
```

### Option 3 : Docker (Avancé)

Créer `Dockerfile` :

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m spacy download fr_core_news_md

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app/smartsum_app.py"]
```

**Build et run :**
```bash
docker build -t smartsum .
docker run -p 8501:8501 smartsum
```

---

## 📁 Structure des Fichiers

```
SmartSum/
├── app/
│   └── smartsum_app.py          # Application Streamlit principale
├── src/
│   ├── preprocessing/           # Modules preprocessing
│   ├── summarization/           # Modules résumés
│   ├── qa/                      # Modules RAG/QA
│   └── evaluation/              # Évaluation
├── tests/                       # Tests unitaires
├── scripts/                     # Scripts utilitaires
├── docs/                        # Documentation
├── data/                        # Données
├── results/                     # Résultats
├── .venv/                       # Environnement virtuel
├── requirements.txt             # Dépendances
├── run_smartsum.bat            # Lancement Windows
├── run_smartsum.sh             # Lancement Linux/Mac
└── README.md                    # Documentation principale
```

---

## ⚙️ Configuration Avancée

### Augmenter Taille Upload

Dans `.streamlit/config.toml` :

```toml
[server]
maxUploadSize = 500  # 500 MB
```

### Désactiver Telemetry

```toml
[browser]
gatherUsageStats = false
```

### Thème Personnalisé

```toml
[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#0E1117"
secondaryBackgroundColor = "#262730"
textColor = "#FAFAFA"
font = "monospace"
```

---

## 📊 Monitoring et Logs

### Logs Streamlit

**Localisation :**
- Windows : `%USERPROFILE%\.streamlit\logs\`
- Linux/Mac : `~/.streamlit/logs/`

**Afficher logs en temps réel :**
```bash
# Lancer avec logs verbeux
streamlit run app/smartsum_app.py --logger.level debug
```

### Métriques d'Usage

**Dans l'application :**
- Streamlit affiche métriques dans le terminal
- Nombre de reruns
- Temps d'exécution

---

## 🔐 Sécurité

### Pour Usage Local

- ✅ Pas de configuration spéciale nécessaire
- ✅ Documents restent locaux

### Pour Accès Réseau

**Recommandations :**
1. Utiliser firewall
2. Limiter accès au réseau local
3. Pas de documents sensibles sans authentification

### Pour Production

**À ajouter :**
1. Authentification utilisateurs
2. HTTPS (certificat SSL)
3. Rate limiting
4. Validation stricte uploads
5. Logs d'audit

---

## ✅ Checklist de Déploiement

### Local (Développement/Personnel)

- [ ] Python 3.11 installé
- [ ] Environnement virtuel créé
- [ ] Dépendances installées
- [ ] Tests passent
- [ ] Application démarre
- [ ] Upload document fonctionne
- [ ] Résumé fonctionne
- [ ] QA fonctionne

### Réseau Local (Équipe)

- [ ] Toutes étapes Local ✓
- [ ] IP locale identifiée
- [ ] Firewall configuré
- [ ] Port 8501 ouvert
- [ ] Accès testé depuis autre machine
- [ ] Performance acceptable

### Production (Public)

- [ ] Toutes étapes Réseau Local ✓
- [ ] Serveur dédié
- [ ] HTTPS configuré
- [ ] Authentification activée
- [ ] Monitoring en place
- [ ] Backups configurés
- [ ] Documentation utilisateur

---

## 📞 Support

**Documentation :**
- Guide utilisateur : `docs/STREAMLIT_GUIDE.md`
- Architecture : `docs/rag_architecture.md`
- Tests : `pytest tests/`

**Problèmes communs :**
- Voir section "Dépannage" ci-dessus
- Consulter logs Streamlit
- Vérifier tests unitaires

---

**Version :** 1.0  
**Auteur :** SmartSum Team  
**Date :** 2026-12-20  
**Licence :** Projet Académique

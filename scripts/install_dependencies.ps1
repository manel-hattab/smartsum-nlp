# Script d'installation des dépendances pour SmartSum
# À exécuter depuis la racine du projet après activation de .venv

Write-Host "=== Installation des dépendances SmartSum ===" -ForegroundColor Green

# Mise à jour de pip
Write-Host "`nMise à jour de pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Installation des packages de base
Write-Host "`nInstallation des packages de base..." -ForegroundColor Yellow
pip install PyMuPDF==1.23.8
pip install pandas==2.1.4 numpy==1.26.2
pip install networkx==3.2.1

# Installation de scikit-learn
Write-Host "`nInstallation de scikit-learn..." -ForegroundColor Yellow
pip install scikit-learn==1.3.2

# Installation de spaCy
Write-Host "`nInstallation de spaCy..." -ForegroundColor Yellow
pip install spacy==3.7.2

# Installation de Streamlit
Write-Host "`nInstallation de Streamlit..." -ForegroundColor Yellow
pip install streamlit==1.29.0

# Installation des outils de développement
Write-Host "`nInstallation des outils de développement..." -ForegroundColor Yellow
pip install jupyter==1.0.0 ipykernel==6.27.1
pip install pytest==7.4.3 pytest-cov==4.1.0

# Installation des outils d'évaluation
Write-Host "`nInstallation des outils d'évaluation..." -ForegroundColor Yellow
pip install rouge-score==0.1.2

# Installation des utilitaires
Write-Host "`nInstallation des utilitaires..." -ForegroundColor Yellow
pip install tqdm==4.66.1 python-dotenv==1.0.0

# Téléchargement du modèle spaCy français
Write-Host "`nTéléchargement du modèle spaCy français (fr_core_news_md)..." -ForegroundColor Yellow
python -m spacy download fr_core_news_md

Write-Host "`n=== Installation terminée ===" -ForegroundColor Green
Write-Host "Pour activer l'environnement virtuel, exécutez :" -ForegroundColor Cyan
Write-Host ".venv\Scripts\activate" -ForegroundColor Cyan

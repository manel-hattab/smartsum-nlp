#!/bin/bash
echo "============================================"
echo "SmartSum - Lancement de l'application"
echo "============================================"
echo ""

# Aller dans le répertoire du script
cd "$(dirname "$0")"

echo "Activation de l'environnement virtuel..."
source .venv/bin/activate

echo ""
echo "Lancement de Streamlit..."
echo ""
echo "L'application va s'ouvrir dans votre navigateur."
echo "Pour arrêter : Ctrl+C"
echo ""

streamlit run app/smartsum_app.py

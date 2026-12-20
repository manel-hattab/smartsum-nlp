@echo off
echo ============================================
echo SmartSum - Lancement de l'application
echo ============================================
echo.

cd /d %~dp0

echo Activation de l'environnement virtuel...
call .venv\Scripts\activate.bat

echo.
echo Lancement de Streamlit...
echo.
echo L'application va s'ouvrir dans votre navigateur.
echo Pour arreter : Ctrl+C
echo.

streamlit run app/smartsum_app.py

pause

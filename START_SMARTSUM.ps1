# SmartSum Launcher Script
# Run this script to start SmartSum with the QA feature

Write-Host "=" -ForegroundColor Cyan -NoNewline; Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host " SmartSum - Automatic Summarization & Question Answering" -ForegroundColor Green
Write-Host "=" -ForegroundColor Cyan -NoNewline; Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "[1/3] Activating virtual environment..." -ForegroundColor Yellow
    & ".\.venv\Scripts\Activate.ps1"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Could not activate virtual environment" -ForegroundColor Red
        Write-Host "Make sure .venv exists. Run: python -m venv .venv" -ForegroundColor Red
        pause
        exit 1
    }
    Write-Host "      Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "[1/3] Virtual environment already active" -ForegroundColor Green
}

# Verify dependencies
Write-Host "[2/3] Verifying dependencies..." -ForegroundColor Yellow
python scripts/verify_qa_tab.py
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Dependency check failed!" -ForegroundColor Red
    Write-Host "Run: pip install -r requirements.txt" -ForegroundColor Yellow
    pause
    exit 1
}

# Launch Streamlit
Write-Host ""
Write-Host "[3/3] Launching SmartSum..." -ForegroundColor Yellow
Write-Host ""
Write-Host "The app will open in your browser at: http://localhost:8501" -ForegroundColor Cyan
Write-Host ""
Write-Host "Features available:" -ForegroundColor White
Write-Host "  Tab 1: Résumé Automatique (TextRank, Lead-3, TF-IDF, mT5)" -ForegroundColor White
Write-Host "  Tab 2: Question Answering (Ask questions about your document)" -ForegroundColor White
Write-Host "  Tab 3: Comparaison des Méthodes" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""
Write-Host ("=" * 60) -ForegroundColor Cyan

streamlit run app/smartsum_app.py

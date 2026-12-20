# PowerShell script to run Streamlit with diagnostic output
# Captures all console output to help diagnose the crash

Write-Host "=" -NoNewline; Write-Host ("=" * 79)
Write-Host "STREAMLIT DIAGNOSTIC MODE"
Write-Host "=" -NoNewline; Write-Host ("=" * 79)
Write-Host ""
Write-Host "This will start Streamlit in diagnostic mode."
Write-Host "The console output will show the EXACT error when you click the mT5 button."
Write-Host ""
Write-Host "Instructions:"
Write-Host "  1. Wait for Streamlit to start"
Write-Host "  2. Open the browser to the displayed URL"
Write-Host "  3. Upload test_document.txt"
Write-Host "  4. Select 'mT5 (Abstractif)' from dropdown"
Write-Host "  5. Click 'Générer le résumé (DIAGNOSTIC)'"
Write-Host "  6. Watch this console for the error"
Write-Host ""
Write-Host "Press Enter to start..."
$null = Read-Host

Write-Host ""
Write-Host "Starting Streamlit..." -ForegroundColor Green
Write-Host ""

# Set environment for better error messages
$env:PYTHONUNBUFFERED = "1"
$env:STREAMLIT_SERVER_HEADLESS = "false"

# Run Streamlit with diagnostic app
python -m streamlit run app/smartsum_app_diagnostic.py

Write-Host ""
Write-Host "Streamlit stopped."
Write-Host ""
Write-Host "Check streamlit_diagnostic.log for detailed error trace."

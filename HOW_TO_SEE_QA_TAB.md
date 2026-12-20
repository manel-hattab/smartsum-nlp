# How to See the QA Tab in SmartSum

## The QA Tab IS Already There!

The Question Answering tab is **already implemented** in the code. If you don't see it, follow these steps:

## Quick Start (Recommended)

```powershell
# Simply run this script:
.\START_SMARTSUM.ps1
```

This will:
1. Activate the virtual environment
2. Verify all dependencies
3. Launch SmartSum with all 3 tabs visible

## Manual Start

### Step 1: Activate Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 2: Verify Everything Works

```powershell
python scripts/verify_qa_tab.py
```

You should see:
```
✅ ALL CHECKS PASSED - QA Tab should be visible!
```

### Step 3: Stop Any Running Streamlit Instances

If Streamlit is already running, **stop it first**:
- Press `Ctrl + C` in the terminal where it's running
- Or close all browser tabs with `localhost:8501`
- Or run: `taskkill /F /IM streamlit.exe` (Windows)

### Step 4: Clear Streamlit Cache

```powershell
# Clear Streamlit cache
Remove-Item -Recurse -Force $env:USERPROFILE\.streamlit\cache -ErrorAction SilentlyContinue
```

### Step 5: Launch Fresh

```powershell
streamlit run app/smartsum_app.py
```

## What You Should See

When the app opens in your browser (`http://localhost:8501`), you should see **3 TABS**:

```
┌─────────────────────┬────────────────────────┬──────────────────────────┐
│ Résumé Automatique  │  Question Answering    │  Comparaison des Méthodes│
└─────────────────────┴────────────────────────┴──────────────────────────┘
```

### Tab 1: Résumé Automatique
- Choose summarization method
- Generate summaries

### Tab 2: Question Answering  ← **THIS IS THE QA TAB!**
- Upload a document first (in sidebar)
- Wait for indexing
- Type your question in French
- Click "Rechercher"
- See answer, confidence score, and supporting passages

### Tab 3: Comparaison des Méthodes
- Compare all summarization methods side by side

## Troubleshooting

### "I still don't see 3 tabs"

1. **Hard refresh your browser:**
   - Windows/Linux: `Ctrl + Shift + R`
   - Mac: `Cmd + Shift + R`

2. **Check browser console for errors:**
   - Press `F12`
   - Look for red error messages

3. **Try a different browser:**
   - Chrome, Firefox, or Edge

4. **Check Streamlit is running correctly:**
   ```powershell
   # You should see this in terminal:
   You can now view your Streamlit app in your browser.
   Local URL: http://localhost:8501
   ```

### "QA tab is there but shows an error"

If you see the QA tab but get an error when clicking it:

```powershell
# Reinstall dependencies
pip install -r requirements.txt

# Test QA pipeline
python scripts/test_qa_pipeline.py
```

### "The app crashes when I click QA tab"

Check the terminal where Streamlit is running for error messages. Common issues:

1. **Wrong transformers version:**
   ```powershell
   pip install transformers==4.30.2
   ```

2. **Wrong torch version:**
   ```powershell
   pip install torch==2.1.0
   ```

3. **Missing protobuf:**
   ```powershell
   pip install "protobuf<3.21"
   ```

## Verification Checklist

Run these commands to verify everything:

```powershell
# 1. Check Python packages
python -c "import transformers; print(f'transformers: {transformers.__version__}')"
python -c "import torch; print(f'torch: {torch.__version__}')"

# 2. Test QA pipeline
python scripts/test_qa_pipeline.py

# 3. Verify app structure
python scripts/verify_qa_tab.py

# 4. Launch app
streamlit run app/smartsum_app.py
```

All should pass with ✓ checkmarks.

## Still Having Issues?

1. **Close ALL browser tabs** with `localhost:8501`
2. **Stop the terminal** running Streamlit (Ctrl+C)
3. **Restart your terminal/PowerShell**
4. Run the Quick Start script again:
   ```powershell
   .\START_SMARTSUM.ps1
   ```

## Expected Package Versions

```
transformers==4.30.2  ✓
torch==2.1.0          ✓
protobuf<3.21         ✓
streamlit==1.29.0     ✓
```

Check with:
```powershell
pip list | Select-String -Pattern "transformers|torch|protobuf|streamlit"
```

## Screenshot of What You Should See

After uploading a document, the app should show:

```
╔═══════════════════════════════════════════════════════╗
║  📄 SmartSum                                          ║
║  Résumé automatique et Question Answering             ║
╠═══════════════════════════════════════════════════════╣
║                                                       ║
║  📊 Informations du Document                          ║
║  [Document stats here]                                ║
║                                                       ║
║  ┌─────────────┬──────────────────┬──────────────┐  ║
║  │   Résumé    │ Question Answer  │ Comparaison  │  ║
║  │ Automatique │                  │ des Méthodes │  ║
║  └─────────────┴──────────────────┴──────────────┘  ║
║                                                       ║
║  [Content of selected tab appears here]              ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝
```

The 3 tabs should be visible at all times after uploading a document!

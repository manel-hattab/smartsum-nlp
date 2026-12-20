# Quick Start - SmartSum with QA Feature

## Installation

1. **Activate virtual environment**:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install/Update dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Verify installation**:
   ```powershell
   python scripts/test_qa_pipeline.py
   ```

## Launching SmartSum

```powershell
streamlit run app/smartsum_app.py
```

The application will open in your default browser at `http://localhost:8501`

## Using the QA Feature

### 1. Upload a Document

- Click "Browse files" in the sidebar
- Select a French PDF or TXT file
- Wait for processing confirmation

### 2. Navigate to Question Answering Tab

Click on the **"Question Answering"** tab (second tab)

### 3. Ask Questions

- Type your question in French in the text input field
- Click the **"Rechercher"** button
- View the answer, confidence score, and supporting passages

### 4. Continue the Conversation

- Previous questions and answers remain visible
- Ask follow-up questions
- Build a conversation about your document

## Example Questions

For a document about the Eiffel Tower:

```
✓ Quand la tour Eiffel a-t-elle été construite ?
✓ Quelle est la hauteur de la tour Eiffel ?
✓ Pourquoi la tour Eiffel a-t-elle été construite ?
```

## Understanding the Results

### High Confidence (> 0.5)
```
✅ Réponse trouvée
Score de confiance : 0.91
Réponse : 1889
```
The model is confident in the answer.

### Low Confidence (< 0.1)
```
⚠️ Informations insuffisantes
Score de confiance : 0.03
```
The answer might not be in the document.

### Medium Confidence (0.1 - 0.5)
```
⚠️ Réponse potentielle (faible confiance)
Score de confiance : 0.32
Réponse : La tour Eiffel
```
The answer is uncertain - verify with supporting passages.

## Features

✓ **Extractive QA**: Finds exact answers in your document  
✓ **French Language Support**: Optimized for French text  
✓ **Confidence Scores**: Know how reliable each answer is  
✓ **Supporting Passages**: See where answers come from  
✓ **Conversation History**: Review previous Q&A  
✓ **No Page Resets**: Session state preserved across questions

## Troubleshooting

### "Module not found" errors
```powershell
pip install -r requirements.txt
```

### QA feature not loading
```powershell
python scripts/test_qa_pipeline.py
```
This will verify the QA pipeline is correctly installed.

### Slow first question
The model downloads on first use (~500 MB). Subsequent questions are fast.

### "Transformers version" error
Ensure you have transformers 4.30.2:
```powershell
pip install transformers==4.30.2
```

## Technical Details

- **QA Model**: `etalab-ia/camembert-base-squadFR-fquad-piaf`
- **Retrieval**: TF-IDF based passage retrieval
- **Context**: Top 3 most relevant passages
- **Max Answer Length**: 100 tokens
- **Device**: CPU (automatically selected)

## Keyboard Shortcuts

- **Ctrl + Enter**: Submit question
- **Ctrl + R**: Reload Streamlit app
- **Ctrl + C**: Stop Streamlit server (in terminal)

## Next Steps

- Try the **Comparison** tab to compare extractive summarization methods
- Experiment with different document types and lengths
- Adjust QA confidence threshold in `src/qa/rag_pipeline.py` if needed

## Need Help?

Check the full documentation:
- `docs/QA_FIX_REPORT.md` - Technical fix details
- `docs/QA_FEATURE_RESTORED.md` - Feature overview
- `README.md` - Project overview

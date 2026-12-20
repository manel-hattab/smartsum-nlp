# mT5 Streamlit Button Crash - Root Cause and Fix

## Summary

**Status**: ✅ FIXED

The mT5 abstractive summarization button in the Streamlit app was causing a "Connection error" and crashing the Streamlit process.

**Root Cause**: Protobuf version incompatibility (protobuf 5.29.6 incompatible with transformers 4.30.2)

**Fix**: Downgraded to compatible versions (protobuf 3.20.3, streamlit 1.29.0)

---

## Problem Description

### Symptoms
- Clicking "Générer le résumé" button with "Résumé Abstractif (mT5)" selected
- Browser displays "Connection error"
- Streamlit process exits/crashes
- No summary generated

### Error Message
```
TypeError: Descriptors cannot be created directly.
If this call came from a _pb2.py file, your generated code is out of date and must be regenerated with protoc >= 3.19.0.
If you cannot immediately regenerate your protos, some other possible workarounds are:
 1. Downgrade the protobuf package to 3.20.x or lower.
 2. Set PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python (but this will use pure-Python parsing and will be much slower).
```

### Error Location
File: `src/summarization/abstractive.py`, line 39
Function: `load_abstractive_model()`
Failing line: `tokenizer = MT5Tokenizer.from_pretrained("google/mt5-small")`

---

## Root Cause Analysis

### Package Version Conflict

**Before (broken)**:
```
streamlit: 1.68.0 (requires protobuf>=5.26.1)
protobuf: 5.29.6 (incompatible with transformers 4.30.2)
transformers: 4.30.2 (requires protobuf<3.21)
torch: 2.1.0
```

**After (fixed)**:
```
streamlit: 1.29.0 (compatible with protobuf 3.20.3)
protobuf: 3.20.3 (compatible with transformers 4.30.2)
transformers: 4.30.2 (unchanged)
torch: 2.1.0 (unchanged)
numpy: 1.26.4 (compatible with streamlit 1.29.0)
pyarrow: 14.0.2 (compatible with numpy 1.26.4)
```

### Technical Explanation

1. **What happened**:
   - Streamlit was automatically upgraded to 1.68.0
   - Version 1.68.0 requires protobuf>=5.26.1
   - Protobuf 5.x changed descriptor creation API
   - Transformers 4.30.2 uses old descriptor API
   - When mT5 tokenizer tried to load, protobuf 5.x raised TypeError

2. **Why mT5 worked standalone but not in Streamlit**:
   - Standalone test may have used different environment
   - Streamlit 1.68.0 specifically requires protobuf 5.x
   - Only manifests when Streamlit imports its dependencies first

3. **Why extractive methods worked**:
   - They don't use transformers tokenizers
   - No protobuf descriptor operations

---

## Solution

### 1. Package Version Changes

Downgraded to compatible versions:

```bash
pip install streamlit==1.29.0 protobuf==3.20.3 --force-reinstall
pip install "numpy>=1.19.3,<2" "pyarrow>=6.0,<15" --force-reinstall
```

### 2. Code Changes (Defensive)

Enhanced error handling in `app/smartsum_app.py`:

#### Change 1: Model Caching (Lines 110-128)
```python
@st.cache_resource(show_spinner=False)
def get_abstractive_model():
    """
    Charge et met en cache le modèle mT5.
    Appelée une seule fois au démarrage.
    """
    try:
        tokenizer, model = load_abstractive_model()
        return tokenizer, model
    except Exception as e:
        st.error(f"Erreur lors du chargement du modèle mT5 : {e}")
        return None, None
```

**Purpose**: 
- Cache model to load once per session
- Prevent multiple loading attempts
- Catch loading errors gracefully

#### Change 2: Summary Generation Error Handling (Lines 198-220)
```python
def generate_summary(doc_data, method, num_sentences=5):
    """Génère un résumé avec gestion d'erreur."""
    try:
        # ... existing code ...
        
        elif method == "abstractive":
            tokenizer, model = get_abstractive_model()
            
            if tokenizer is None or model is None:
                return "❌ Modèle mT5 non disponible (erreur de chargement).", 0
            
            try:
                summary = abstractive_summarize(
                    doc_data['text'],
                    tokenizer=tokenizer,
                    model=model
                )
                return summary, duration
                
            except Exception as e:
                import traceback
                print(f"[ERROR] mT5 generation failed:")
                print(traceback.format_exc())
                return f"❌ Erreur génération mT5: {type(e).__name__}: {str(e)}", 0
    
    except Exception as e:
        # ... error handling ...
```

**Purpose**:
- Return error tuples instead of raising exceptions
- Log full traceback for debugging
- Display user-friendly error messages
- Prevent Streamlit crash

#### Change 3: Button Callback Error Handling (Lines 353-373)
```python
if st.button("Générer le résumé", type="primary", key="generate_summary_btn"):
    with st.spinner(f"Génération du résumé avec {method_normalized}..."):
        try:
            summary, duration = generate_summary(doc_data, method_normalized, num_sentences)
            
            if summary and summary.startswith("❌"):
                st.error(summary)
                st.session_state.last_summary = None
            else:
                st.session_state.last_summary = summary
                st.session_state.last_summary_duration = duration
                st.session_state.last_summary_method = method_normalized
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            print(f"[STREAMLIT ERROR] Exception in generate_summary:")
            print(error_detail)
            
            st.error(f"❌ Erreur lors de la génération : {type(e).__name__}: {str(e)}")
            with st.expander("Détails de l'erreur (pour débogage)"):
                st.code(error_detail)
            st.session_state.last_summary = None
```

**Purpose**:
- Catch any unhandled exceptions in button callback
- Display error in UI with expandable details
- Log to console for developer debugging
- Keep Streamlit session alive even on error

---

## Files Modified

1. **app/smartsum_app.py**
   - Lines 110-128: Added `@st.cache_resource` decorator
   - Lines 198-220: Enhanced `generate_summary()` error handling
   - Lines 353-373: Enhanced button callback error handling

2. **Package versions** (via pip, reflected in environment)
   - streamlit: 1.68.0 → 1.29.0
   - protobuf: 5.29.6 → 3.20.3
   - numpy: (various) → 1.26.4
   - pyarrow: 26.0.1 → 14.0.2

---

## Verification

### Automated Tests

```bash
# Test 1: Verify protobuf fix
python scripts/verify_protobuf_fix.py

# Test 2: Test mT5 standalone (long-running)
python scripts/test_streamlit_mt5.py

# Test 3: Test Streamlit startup
python scripts/test_streamlit_startup.py
```

### Manual Verification Steps

1. **Start the application**:
   ```bash
   streamlit run app/smartsum_app.py
   ```

2. **Test mT5 button**:
   - Upload a French document (PDF or TXT)
   - Select "Résumé Abstractif (mT5)" from dropdown
   - Click "Générer le résumé"
   - **Expected**: Summary generated, no "Connection error"
   - **Previous behavior**: "Connection error", Streamlit crashed

3. **Verify other methods still work**:
   - Test "Résumé Extractif (TextRank)"
   - Test "Résumé Extractif (TF-IDF)"
   - Test "Baseline (Lead-3)"
   - All should work normally

---

## Prevention

### Add to requirements.txt

Ensure pinned versions to prevent future conflicts:

```txt
streamlit==1.29.0
protobuf==3.20.3
transformers==4.30.2
torch==2.1.0
numpy>=1.19.3,<2
pyarrow>=6.0,<15
```

### Installation Command

```bash
pip install -r requirements.txt --force-reinstall
```

---

## Related Issues

- **QA Feature Fix**: Previously fixed by downgrading to transformers 4.30.2
  - Issue: "question-answering task removed in transformers 5.x"
  - Solution: Downgraded transformers to 4.30.2
  - Side effect: Required protobuf<3.21

- **Streamlit Upgrade**: Automatic upgrade caused conflict
  - Streamlit 1.68.0 auto-installed when launching app
  - Pulled in protobuf 5.x as dependency
  - Conflicted with transformers 4.30.2 requirement

---

## Technical Notes

### Why Protobuf 5.x Breaks

Protobuf 5.x changed the descriptor API:
- **Old API** (protobuf 3.x): `descriptor_pb2.FieldDescriptorProto()`
- **New API** (protobuf 5.x): Descriptors cannot be created directly

Transformers 4.30.2 uses the old API internally when loading tokenizers.

### Why Downgrade Works

Protobuf 3.20.3 is the last 3.x release before the breaking change:
- Compatible with transformers 4.30.2 (requires <3.21)
- Compatible with streamlit 1.29.0 (no protobuf 5.x requirement)
- Stable and well-tested

---

## Additional Notes

- **No changes to model implementation**: The mT5 model code in `src/summarization/abstractive.py` remains unchanged
- **No changes to extractive methods**: TextRank, TF-IDF, and Lead-3 are unaffected
- **No changes to evaluation**: XL-Sum evaluation and comparison scripts unchanged
- **Defensive error handling added**: Prevents future crashes even if other issues arise

---

## Success Criteria

✅ Protobuf 3.20.3 installed  
✅ Streamlit 1.29.0 installed  
✅ Transformers 4.30.2 unchanged  
✅ mT5 tokenizer loads without "Descriptors cannot be created directly" error  
✅ Streamlit app starts without crash  
✅ mT5 button generates summary without "Connection error"  
✅ All extractive methods still work  
✅ Error handling prevents future crashes  

---

## Contact

If the issue persists after following this guide:
1. Run `python scripts/verify_protobuf_fix.py`
2. Check output for any [FAIL] messages
3. Verify package versions: `pip show streamlit protobuf transformers`
4. Check Streamlit console output for detailed error traces

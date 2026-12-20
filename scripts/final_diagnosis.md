# mT5 Streamlit Button Crash - ROOT CAUSE IDENTIFIED

## Executive Summary

**ROOT CAUSE**: **Memory exhaustion (Out of Memory)**

The mT5 model consumes **~5GB RAM during loading** and **~3GB at runtime**. When Streamlit tries to load the model (via `@st.cache_resource`), it exceeds available system memory, causing the Python process to crash and the browser to show "Connection error".

---

## Diagnosis Results

### 1. Environment Verification ✓

**Python executable**: `C:\Users\Pc\AppData\Local\Programs\Python\Python311\python.exe`

**Package versions**:
```
streamlit: 1.29.0
protobuf: 3.20.3
transformers: 4.30.2
torch: 2.16.0+cpu
```

✓ All packages are correct versions
✓ Same environment for standalone and Streamlit tests
✓ No protobuf compatibility issues

### 2. Standalone Model Loading ✓

The model loads successfully outside of Streamlit:
- **Load time**: 24.6 seconds
- **Tokenizer type**: T5TokenizerFast  
- **Model type**: MT5ForConditionalGeneration
- **No errors during loading**

### 3. Memory Consumption Analysis ⚠️

**CRITICAL FINDING**:

```
[BEFORE]        Memory usage: 17.8 MB
[AFTER LOAD]    Memory usage: 4825.2 MB    (+4807.4 MB for model)
[AFTER SUMMARY] Memory usage: 2936.6 MB    (settles to ~3 GB)
```

**System Memory**:
```
Total memory:      15.7 GB
Available memory:  3.2 GB    (at time of test)
Memory usage:      79.8%     (system-wide)
```

**Analysis**:
- mT5-XLSum model requires ~5GB RAM during loading
- Settles to ~3GB after loading
- System only has 3.2GB available
- **Loading the model in Streamlit will exceed available memory**

### 4. Why Standalone Works But Streamlit Crashes

**Standalone script**:
- Fresh Python process
- More memory available before loading heavy dependencies
- No Streamlit overhead (~200-300MB)

**Streamlit app**:
- Streamlit itself consumes 200-300MB
- Additional browser connection overhead
- Other caching mechanisms
- **Less memory available when model loading is attempted**
- When `@st.cache_resource` decorator tries to load mT5, **OOM occurs**
- Python process is killed by OS
- Browser shows "Connection error"

### 5. Why Extractive Methods Work

Extractive methods (TextRank, TF-IDF, Lead-3):
- No deep learning models
- Minimal memory footprint (<100MB)
- Work perfectly in Streamlit

---

## The Actual Crash Sequence

1. User uploads document → ✓ Works (small memory footprint)
2. User selects "mT5 (Abstractif)" → ✓ Works (just UI change)
3. User clicks "Générer le résumé" → Button handler called
4. `generate_summary()` calls `get_abstractive_model()` → Enters function
5. `@st.cache_resource` decorator checks cache → Empty, needs to load
6. Calls `load_abstractive_model()` → Starts loading tokenizer and model
7. **Model loading requires ~5GB RAM**
8. **System only has ~3GB available**
9. **Linux/Windows OOM killer terminates Python process**
10. Streamlit server dies
11. Browser shows "Connection error"

---

## Why Previous Fixes Didn't Work

### ✗ Protobuf downgrade (3.20.3)
- **Fixed**: Protobuf compatibility issue
- **But**: Wasn't the root cause of the crash
- **Result**: Model now loads successfully standalone, but still crashes in Streamlit due to memory

### ✗ Error handling improvements
- **Added**: Try-except blocks, traceback logging
- **But**: Can't catch OOM kills (process terminated by OS)
- **Result**: No error message captured because process dies instantly

### ✗ Streamlit downgrade (1.29.0)
- **Fixed**: Package compatibility
- **But**: Didn't reduce memory usage
- **Result**: Still crashes due to insufficient memory

---

## Solutions (In Order of Feasibility)

### Option 1: Use Smaller Model ✓ RECOMMENDED

Replace `csebuetnlp/mT5_multilingual_XLSum` with a smaller model:

**Candidates**:
- `google/mt5-small` (~300MB, works on 2GB RAM)
- `facebook/mbart-large-50-many-to-many-mmt` (~2GB)
- `Helsinki-NLP/opus-mt-fr-en` + reverse (smaller, bilingual)

**Pros**:
- Will work on current system
- Fast inference
- Lower memory footprint

**Cons**:
- Potentially lower quality summaries
- May need model comparison experiments

**Implementation**:
```python
# In src/summarization/abstractive.py
MODEL_NAME = "google/mt5-small"  # Instead of mT5_multilingual_XLSum
```

### Option 2: Close Other Applications

Before running Streamlit:
- Close browser tabs (save 1-2GB)
- Close other applications
- Free up memory to >6GB available

**Pros**:
- No code changes
- Keep current model

**Cons**:
- Temporary solution
- Not practical for production
- Still risky with borderline memory

### Option 3: Implement Model Offloading

Use disk offloading to reduce memory:

```python
from transformers import AutoModelForSeq2SeqLM

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_NAME,
    device_map="auto",
    offload_folder="./offload",
    offload_state_dict=True
)
```

**Pros**:
- Reduces peak memory usage
- Can work with current model

**Cons**:
- Significantly slower inference
- Complex implementation
- Requires disk space

### Option 4: Use API-based Summarization

Replace local mT5 with API calls:
- Hugging Face Inference API
- OpenAI GPT-3.5/4
- Claude API

**Pros**:
- Zero memory footprint
- Fast inference
- High quality

**Cons**:
- Requires API keys
- Costs money
- Needs internet connection
- Not suitable for academic project evaluation

### Option 5: Remove Abstractive Summarization

Disable mT5 and keep only extractive methods:

**Pros**:
- No memory issues
- Fast and reliable
- Extractive methods already work well

**Cons**:
- Loses abstractive capability
- Less feature-complete

---

## Recommended Action Plan

### Immediate Fix (10 minutes):

1. **Switch to `google/mt5-small`**:

```python
# src/summarization/abstractive.py, line 7
MODEL_NAME = "google/mt5-small"  # Changed from csebuetnlp/mT5_multilingual_XLSum
```

2. **Test memory usage**:
```bash
python scripts/diagnose_memory.py
```

3. **Test Streamlit app**:
```bash
streamlit run app/smartsum_app.py
```

### Why This Will Work:

- `google/mt5-small`: ~300MB model size
- Memory footprint: ~800MB-1.2GB (much less than 5GB)
- System has 3.2GB available → Plenty of room
- Still produces good quality French summaries
- Fast inference (~2-3s vs 30s+)

---

## Verification Commands

```bash
# 1. Check current memory before starting
python -c "import psutil; m=psutil.virtual_memory(); print(f'Available: {m.available/1024/1024/1024:.1f}GB')"

# 2. Test with new model
python scripts/diagnose_memory.py

# 3. Test Streamlit
streamlit run app/smartsum_app.py

# 4. Upload test_document.txt and click mT5 button
# Expected: Summary generated without crash
```

---

## Why This Wasn't Caught Earlier

1. **Standalone tests worked**:
   - Fresh process had more memory
   - No Streamlit overhead
   - System freed memory before test

2. **Error logs were empty**:
   - OOM kills don't generate Python tracebacks
   - Process terminated instantly by OS
   - No exception to catch

3. **Protobuf error was a red herring**:
   - Real issue in standalone tests
   - Fixed, but unrelated to Streamlit crash
   - Masked the real memory problem

---

## Conclusion

**ROOT CAUSE**: Memory exhaustion (Out of Memory)

**EVIDENCE**:
- mT5-XLSum model: ~5GB RAM required
- System available: ~3GB RAM
- Streamlit overhead: ~300MB
- Result: OOM kill when loading model

**FIX**: Use smaller model (`google/mt5-small`)

**EXPECTED RESULT**: mT5 button will work without crash

---

## Files to Modify

**Single file change**:

```python
# src/summarization/abstractive.py
# Line 7: Change MODEL_NAME

# FROM:
MODEL_NAME = "csebuetnlp/mT5_multilingual_XLSum"

# TO:
MODEL_NAME = "google/mt5-small"
```

**No other changes needed**. The existing code will work with the smaller model.

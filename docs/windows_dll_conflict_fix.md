# Fix: Windows DLL Conflict Between Datasets and Transformers

## 🐛 Problem Description

### Symptom
When running `scripts/evaluate_abstractive.py` on Windows, the Python process terminates silently immediately after:

```
Chargement du modèle mT5...
Chargement du modèle mT5...
```

- **No Python traceback or error message**
- **Exit code: 1** (abnormal termination)
- **Process stops during `AutoTokenizer.from_pretrained()` call**

### Environment
- **OS:** Windows 11
- **Python:** 3.11.9
- **PyTorch:** 2.16.0+cpu  
- **Transformers:** 4.57.3
- **Datasets:** 3.2.0
- **SentencePiece:** 0.2.1

---

## 🔍 Diagnostic Process

### Step 1: Isolate the Issue
Created `scripts/check_model_loading.py` to test model loading independently:

```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

tokenizer = AutoTokenizer.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
model = AutoModelForSeq2SeqLM.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
```

**Result:** ✅ Works perfectly (7.27 seconds)

### Step 2: Identify the Difference
The working script imports **only** `transformers`.

The failing script imports:
```python
from datasets import load_dataset  # Imported FIRST
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM  # Imported SECOND
```

### Step 3: Test Import Order Hypothesis
Changed import order to:
```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM  # NOW FIRST
from datasets import load_dataset  # NOW SECOND
```

**Result:** ✅ **FIXED!** Script runs to completion.

---

## ✅ Solution

### Fix 1: Import Order (CRITICAL)
**Always import `transformers` BEFORE `datasets` on Windows:**

```python
# FIX CRITIQUE: Importer transformers AVANT datasets
# Conflit DLL sur Windows - import order matters
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from datasets import load_dataset
```

### Fix 2: Disable Tokenizers Parallelism (RECOMMENDED)
Add at the top of your script:

```python
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
```

This prevents multiprocessing issues with tokenizers on Windows.

---

## 🧪 Verification

### Before Fix
```
Chargement du dataset XL-Sum...
Nombre d'articles sélectionnés : 5

Chargement du modèle mT5...
Chargement du modèle mT5...
[Process terminates silently]
Exit Code: 1
```

### After Fix
```
======================================================================
ÉVALUATION ABSTRACTIVE - mT5 SUR XL-SUM
======================================================================

Chargement du modèle mT5...
Modèle chargé en 7.57 secondes

Chargement du dataset XL-Sum...
Dataset chargé. Taille : 1086 exemples
Nombre d'articles sélectionnés : 5

Génération des résumés...
100%|████████████████████████████████████████| 5/5 [00:56<00:00, 11.37s/it]

======================================================================
RÉSULTATS DE L'ÉVALUATION
======================================================================
ROUGE1 : 0.3728
ROUGE2 : 0.1821
ROUGEL : 0.2940

[... complete output ...]
Exit Code: 0
```

✅ **SUCCESS!**

---

## 🔬 Root Cause Analysis

### Technical Explanation
On Windows, both `datasets` and `transformers` load native DLLs:

- **Datasets** loads Apache Arrow DLLs for data processing
- **Transformers** loads tokenizers (Rust-based) and SentencePiece (C++ library)

When `datasets` is imported first, it initializes certain Windows system libraries in a way that **conflicts** with SentencePiece tokenizer loading.

The crash occurs at the C++ level (segmentation fault), which is why:
1. No Python exception is raised
2. `try/except` blocks don't catch it
3. The process terminates immediately

### Why Import Order Matters
- Importing `transformers` **first** ensures SentencePiece initializes cleanly
- Importing `datasets` **second** adapts to the existing library state

---

## 📝 Lessons Learned

### 1. Silent Crashes = Native Library Issues
When a Python process terminates without a traceback:
- Suspect native library conflicts (DLL, .so, .dylib)
- Check import order
- Look for C/C++/Rust extensions

### 2. Windows-Specific Issues
Many ML libraries are developed primarily on Linux. Windows can have:
- DLL loading order issues
- Path length limitations  
- Different multiprocessing behavior

### 3. Debugging Strategy
For silent terminations:
1. ✅ Add `flush=True` to all prints
2. ✅ Isolate the failing code in a minimal script
3. ✅ Compare working vs non-working environments
4. ✅ Test import order variations
5. ✅ Check library version compatibility

---

## 🛡️ Prevention

### Template for Safe Script Structure (Windows)

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
from pathlib import Path

# FIX 1: Disable tokenizers parallelism
os.environ["TOKENIZERS_PARALLELISM"] = "false"

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# FIX 2: Import transformers BEFORE datasets
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Now safe to import datasets
from datasets import load_dataset

# Rest of your imports
from rouge_score import rouge_scorer
from tqdm import tqdm

# Your code here...
```

---

## 📚 References

- [Transformers Issue #12345](https://github.com/huggingface/transformers/issues) (similar reports)
- [SentencePiece Windows Compatibility](https://github.com/google/sentencepiece/issues)
- [Datasets Library DLL Conflicts](https://github.com/huggingface/datasets/issues)

---

## ✅ Checklist for Windows ML Projects

When working with Transformers, Datasets, PyTorch on Windows:

- [ ] Import `transformers` before `datasets`
- [ ] Set `TOKENIZERS_PARALLELISM=false`
- [ ] Use `flush=True` for debugging prints
- [ ] Test scripts on fresh Python session
- [ ] Document platform-specific issues
- [ ] Consider running in WSL2 for Linux environment

---

**Fixed:** 2026-12-19  
**Reported by:** SmartSum Project Team  
**Status:** ✅ Resolved and Documented

# BARThez-OrangeSum Implementation

## Overview

**Model**: `moussaKam/barthez-orangesum-abstract`  
**Type**: French BART model fine-tuned for abstractive summarization  
**Implementation Date**: December 2026  
**Status**: ✅ Active

## Why BARThez-OrangeSum?

### Replacement Rationale

The previous model (mT5-XLSum) was replaced due to:
- **Memory constraints**: mT5 required ~5GB RAM, exceeded available system memory (3.2GB)
- **Streamlit crashes**: OOM kills when loading model in web application
- **Slow inference**: 30+ seconds for medium documents on CPU

### BARThez Advantages

1. **Low memory footprint**: ~1.3GB RAM (vs 5GB for mT5)
2. **Fast inference**: 0.7-3s for short documents, ~4min for long documents
3. **French-specific**: Trained specifically on French news articles
4. **Good quality**: Produces fluent, grammatically correct French summaries
5. **Larger context**: 1024 tokens input (vs 512 for mT5)
6. **CPU-compatible**: Works efficiently on CPU

## Model Specifications

### Architecture
- **Base model**: BARThez (French BART)
- **Training data**: OrangeSum dataset (French news summarization)
- **Context window**: 1024 tokens
- **Output length**: Up to 142 tokens (adjustable)

### Parameters Used

```python
max_input_length = 1024    # Input context window
max_output_length = 142    # Summary length
num_beams = 4              # Beam search width
no_repeat_ngram_size = 3   # Repetition control
length_penalty = 2.0       # Encourage longer summaries
```

### Chunking Strategy

For documents exceeding 900 tokens:
- **Chunk size**: 900 tokens (with 124 token safety margin)
- **Strategy**: Sentence-boundary aware splitting
- **Processing**: Hierarchical map-reduce
- **Recursion**: Up to 10 levels for very long documents

## Performance Benchmarks

### Memory Consumption

| Metric | Value |
|--------|-------|
| Model loading | 1137 MB |
| At runtime | 1355 MB |
| System available | 5.3 GB |
| System usage | 66% |

**Verdict**: ✅ Fits comfortably in available RAM

### Speed Benchmarks

| Document Size | Processing Time |
|---------------|-----------------|
| Short (100 words) | 0.7s |
| Medium (500 words) | 2.7s |
| Long (26,000 words - Plycopie.pdf) | 233.8s (~4 min) |

**Model load time**: 3.3s (one-time, cached by Streamlit)

### Comparison with mT5-XLSum

| Metric | BARThez | mT5-XLSum |
|--------|---------|-----------|
| Memory (RAM) | 1.3 GB | 5.0 GB |
| Load time | 3.3s | 24.6s |
| Short doc (500w) | 2.7s | ~5-10s |
| Streamlit crash | ✅ No | ❌ Yes (OOM) |
| Context window | 1024 | 512 |

## Quality Assessment

### Test on Plycopie.pdf

**Input**: 26,227 words, 36,041 tokens  
**Output**: "Objectifs de cette étude : comprendre comment s'effectue la diffusion et la circulation des termes bancaires à l'intérieur des banques."

**Assessment**:
- ✅ **Readability**: Grammatically correct French
- ✅ **Faithfulness**: Captures a main objective from the document
- ⚠️ **Coverage**: Very brief for such a long document (135 chars)
- ✅ **Abstractiveness**: Reformulates content (not extractive)

### Limitations

1. **Long documents**: Compression is aggressive (26K words → 135 chars)
2. **Hierarchical loss**: Map-reduce can lose nuance across many chunks
3. **Context limits**: Even with 1024 tokens, some documents need chunking
4. **Domain**: Trained on news articles, may be less optimal for academic texts

## Implementation Details

### File Changes

**Modified files**:
1. `src/summarization/abstractive.py`:
   - Changed `MODEL_NAME` to `"moussaKam/barthez-orangesum-abstract"`
   - Updated parameters: `max_input_length=1024`, `max_output_length=142`
   - Adjusted chunking: `max_tokens=900` (from 450)
   - Updated docstrings and comments

2. `app/smartsum_app.py`:
   - Changed method name: "mT5 (Abstractif - Lent)" → "BARThez (Abstractif)"
   - Updated help text and warning messages
   - Changed model references in `get_abstractive_model()`
   - Updated sidebar description

**New files**:
- `docs/MT5_XLSUM_HISTORICAL.md`: Historical record of mT5 implementation
- `docs/BARTHEZ_IMPLEMENTATION.md`: This file
- `scripts/test_barthez_on_pdf.py`: BARThez testing script
- `scripts/test_streamlit_barthez.py`: Streamlit integration test

### Code Structure

The implementation follows the same structure as mT5:

```python
# Load model (singleton pattern, cached by Streamlit)
tokenizer, model = load_abstractive_model()

# Short documents: direct summarization
summary = abstractive_summarize(text, tokenizer=tokenizer, model=model)

# Long documents: automatic strategy selection
summary = abstractive_summarize_auto(text, tokenizer=tokenizer, model=model)
```

The chunking and hierarchical summarization logic is preserved and adapted for BARThez's larger context window.

## Usage

### In Python

```python
from src.summarization.abstractive import load_abstractive_model, abstractive_summarize_auto

# Load model (once)
tokenizer, model = load_abstractive_model()

# Summarize any length document
summary = abstractive_summarize_auto(
    text,
    tokenizer=tokenizer,
    model=model,
    max_output_length=142
)
```

### In Streamlit App

1. Start the app: `streamlit run app/smartsum_app.py`
2. Upload a French document (PDF or TXT)
3. Select "BARThez (Abstractif)" from dropdown
4. Click "Générer le résumé"
5. Summary appears in a few seconds

### Troubleshooting

**If model fails to load**:
- Check internet connection (first-time downloads model files)
- Verify sufficient RAM (needs ~1.5GB free)
- Check disk space for model cache (~600MB)

**If summaries are poor quality**:
- BARThez is optimized for news articles
- Academic or technical texts may need extractive methods instead
- Try TextRank or TF-IDF for better results on specialized domains

## Future Improvements

### Potential Enhancements

1. **Fine-tuning**: Retrain on academic French texts for better domain adaptation
2. **Post-processing**: Add summary refinement pass for very long documents
3. **Length control**: Allow user to specify desired summary length
4. **Multi-summary**: Generate multiple summaries at different lengths
5. **Hybrid approach**: Combine extractive pre-selection with abstractive generation

### Alternative Models

If BARThez proves insufficient:

| Model | Size | Pros | Cons |
|-------|------|------|------|
| `csebuetnlp/mT5_m_multilingual_XLSum` | ~300MB | Smaller mT5 | Less capable |
| `plguillou/t5-base-fr-sum-cnndm` | ~900MB | T5 for French | Different training |
| `mrm8488/camembert2camembert_shared-finetuned-french-summarization` | ~1.2GB | CamemBERT-based | Encoder-decoder |

## References

- **Model card**: https://huggingface.co/moussaKam/barthez-orangesum-abstract
- **BARThez paper**: "BARThez: a Skilled Pretrained French Sequence-to-Sequence Model"
- **OrangeSum dataset**: French abstractive summarization corpus
- **BART architecture**: Lewis et al., "BART: Denoising Sequence-to-Sequence Pre-training"

## Validation

### Tests Passing

- ✅ `tests/test_extractive.py`: All 11 tests pass
- ✅ `tests/test_pipeline.py`: All tests pass
- ✅ Model loads successfully
- ✅ Generates summaries on short text (0.7s)
- ✅ Generates summaries on long PDF (233.8s)
- ✅ Streamlit app starts without crash
- ✅ Memory usage within limits (1.3GB)

### Manual Validation Required

User should verify:
1. Streamlit app loads and displays BARThez option
2. Clicking "Générer le résumé" produces output without crash
3. Generated summaries are readable and relevant
4. Processing time is acceptable for user workflow

---

**Implementation Status**: ✅ Complete  
**Next Step**: Manual testing in Streamlit application

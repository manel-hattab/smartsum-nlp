# Historical Results: mT5-XLSum Model

## Model Information

**Model**: `csebuetnlp/mT5_multilingual_XLSum`
**Period**: Initial implementation (December 2026)
**Status**: Replaced due to memory constraints (~5GB RAM requirement)

## Reason for Replacement

The mT5-XLSum model was replaced with BARThez-OrangeSum due to:
- **Memory consumption**: ~5GB RAM during loading, ~3GB at runtime
- **System constraints**: Target system had only 3.2GB available RAM
- **Streamlit crashes**: OOM kills when loading model in web application
- **Performance**: Slow inference on CPU (30+ seconds for medium documents)

## Model Configuration

```python
MODEL_NAME = "csebuetnlp/mT5_multilingual_XLSum"

# Parameters used:
max_input_length = 512
max_output_length = 84
num_beams = 4
max_chunk_tokens = 450  # For long documents
```

## Evaluation Results

If evaluation was performed with mT5-XLSum, results would be documented here.

## Implementation Notes

- Used hierarchical map-reduce for long documents
- Chunking strategy: 450 tokens per chunk with sentence boundaries
- Recursive summarization for very long documents
- PyTorch threading configuration for Windows compatibility

## References

- Model card: https://huggingface.co/csebuetnlp/mT5_multilingual_XLSum
- Based on: mT5 (Multilingual T5)
- Fine-tuned on: XL-Sum dataset (multilingual news summarization)

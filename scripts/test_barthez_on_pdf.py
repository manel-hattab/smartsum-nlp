"""
Test BARThez-OrangeSum on the actual Plycopie.pdf document
"""
import sys
import os
from pathlib import Path
import time

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 80)
print("Testing BARThez-OrangeSum on Plycopie.pdf")
print("=" * 80)

# Load document
print("\n[1/4] Loading document...")
from src.preprocessing.pipeline import preprocess_document

pdf_path = PROJECT_ROOT / "data" / "Plycopie.pdf"
if not pdf_path.exists():
    print(f"Error: PDF not found at {pdf_path}")
    sys.exit(1)

doc_data = preprocess_document(str(pdf_path))
print(f"  Document loaded: {doc_data['num_sentences']} sentences")
print(f"  Text length: {len(doc_data['text'])} characters")
print(f"  Word count: {len(doc_data['text'].split())} words")

# Load model
print("\n[2/4] Loading BARThez model...")
from src.summarization.abstractive import load_abstractive_model

start_load = time.time()
tokenizer, model = load_abstractive_model()
load_time = time.time() - start_load
print(f"  Model loaded in {load_time:.1f}s")

# Test on first 500 words (short test)
print("\n[3/4] Testing on excerpt (first 500 words)...")
words = doc_data['text'].split()
excerpt = " ".join(words[:500])

from src.summarization.abstractive import abstractive_summarize

start = time.time()
summary_short = abstractive_summarize(
    excerpt,
    tokenizer=tokenizer,
    model=model,
    max_output_length=142
)
duration_short = time.time() - start

print(f"  Duration: {duration_short:.1f}s")
print(f"  Summary length: {len(summary_short)} chars")
print(f"  Summary: {summary_short[:200]}...")

# Test on full document with auto strategy
print("\n[4/4] Testing on FULL document (auto strategy)...")
from src.summarization.abstractive import abstractive_summarize_auto

start = time.time()
summary_full = abstractive_summarize_auto(
    doc_data['text'],
    tokenizer=tokenizer,
    model=model,
    max_output_length=142
)
duration_full = time.time() - start

print(f"\n  Duration: {duration_full:.1f}s")
print(f"  Summary length: {len(summary_full)} chars")
print(f"\n{'=' * 80}")
print("FULL DOCUMENT SUMMARY:")
print("=" * 80)
print(summary_full)
print("=" * 80)

# Quality assessment
print("\n[QUALITY ASSESSMENT]")
print(f"  Readability: Check if summary is grammatically correct")
print(f"  Relevance: Check if summary captures main topics")
print(f"  Faithfulness: Check if summary is factually consistent")
print(f"  Abstractiveness: Check if summary reformulates (not just extracts)")

print("\n[PERFORMANCE]")
print(f"  Model load time: {load_time:.1f}s")
print(f"  Short excerpt (500 words): {duration_short:.1f}s")
print(f"  Full document ({len(words)} words): {duration_full:.1f}s")

print("\n✓ Test complete")

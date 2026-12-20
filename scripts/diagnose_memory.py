"""
Check if the issue is memory-related
"""
import sys
import os
from pathlib import Path
import psutil
import gc

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

process = psutil.Process()

print("=" * 80)
print("MEMORY DIAGNOSTIC")
print("=" * 80)

# Initial memory
mem_before = process.memory_info().rss / 1024 / 1024
print(f"\n[BEFORE] Memory usage: {mem_before:.1f} MB")

# Load model
print("\nLoading mT5 model...")
from src.summarization.abstractive import load_abstractive_model

tokenizer, model = load_abstractive_model()

mem_after_load = process.memory_info().rss / 1024 / 1024
print(f"\n[AFTER LOAD] Memory usage: {mem_after_load:.1f} MB")
print(f"Model loading consumed: {mem_after_load - mem_before:.1f} MB")

# Test summarization
print("\nGenerating summary...")
from src.summarization.abstractive import abstractive_summarize

test_text = "La tour Eiffel est une tour de fer située à Paris. " * 50

summary = abstractive_summarize(
    test_text,
    tokenizer=tokenizer,
    model=model
)

mem_after_summary = process.memory_info().rss / 1024 / 1024
print(f"\n[AFTER SUMMARY] Memory usage: {mem_after_summary:.1f} MB")
print(f"Summary generation consumed: {mem_after_summary - mem_after_load:.1f} MB")

print(f"\nSummary: {summary}")

# Check total memory
total_mem = psutil.virtual_memory()
print(f"\n[SYSTEM] Total memory: {total_mem.total / 1024 / 1024 / 1024:.1f} GB")
print(f"[SYSTEM] Available memory: {total_mem.available / 1024 / 1024 / 1024:.1f} GB")
print(f"[SYSTEM] Memory usage: {total_mem.percent}%")

if mem_after_summary > 2000:  # > 2GB
    print(f"\n⚠️  WARNING: High memory usage ({mem_after_summary:.1f} MB)")
    print("This might cause crashes on systems with limited RAM")
else:
    print(f"\n✓ Memory usage is reasonable ({mem_after_summary:.1f} MB)")

print("\n" + "=" * 80)

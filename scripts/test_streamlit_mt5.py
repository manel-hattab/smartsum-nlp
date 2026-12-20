"""
Test mT5 in a Streamlit-like environment to identify crashes
"""

import sys
from pathlib import Path
import traceback

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("Testing mT5 Streamlit Integration")
print("=" * 60)

# Test 1: Import check
print("\n[1/6] Testing imports...")
try:
    from src.summarization.abstractive import (
        load_abstractive_model,
        abstractive_summarize_auto
    )
    print("   ✓ Imports successful")
except Exception as e:
    print(f"   ✗ Import failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 2: Model loading
print("\n[2/6] Testing model loading...")
try:
    tokenizer, model = load_abstractive_model()
    print("   ✓ Model loaded successfully")
except Exception as e:
    print(f"   ✗ Model loading failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 3: Short text summarization
print("\n[3/6] Testing short text summarization...")
short_text = """
La tour Eiffel est une tour en fer située à Paris. Elle a été construite 
en 1889 pour l'Exposition universelle. Elle mesure 324 mètres de hauteur 
et est devenue le symbole de la France.
"""
try:
    summary = abstractive_summarize_auto(
        short_text,
        tokenizer=tokenizer,
        model=model,
        max_output_length=84
    )
    print(f"   ✓ Short text summary: {summary[:80]}...")
except Exception as e:
    print(f"   ✗ Short text failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 4: Medium text summarization
print("\n[4/6] Testing medium text summarization...")
medium_text = short_text * 10  # ~1000 words
try:
    summary = abstractive_summarize_auto(
        medium_text,
        tokenizer=tokenizer,
        model=model,
        max_output_length=84
    )
    print(f"   ✓ Medium text summary: {summary[:80]}...")
except Exception as e:
    print(f"   ✗ Medium text failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 5: Simulate repeated calls (like button clicks)
print("\n[5/6] Testing repeated summarization (simulating button clicks)...")
try:
    for i in range(3):
        summary = abstractive_summarize_auto(
            short_text,
            tokenizer=tokenizer,
            model=model,
            max_output_length=84
        )
        print(f"   ✓ Call {i+1}/3 successful")
except Exception as e:
    print(f"   ✗ Repeated call failed: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 6: Memory check
print("\n[6/6] Checking memory usage...")
try:
    import psutil
    import os
    process = psutil.Process(os.getpid())
    mem_mb = process.memory_info().rss / 1024 / 1024
    print(f"   Current memory usage: {mem_mb:.1f} MB")
    
    if mem_mb > 4000:
        print("   ⚠ Warning: High memory usage (>4GB)")
        print("   This might cause issues on systems with limited RAM")
    else:
        print("   ✓ Memory usage is reasonable")
except ImportError:
    print("   - psutil not installed, skipping memory check")
except Exception as e:
    print(f"   - Memory check failed: {e}")

print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED")
print("\nThe mT5 model works correctly outside Streamlit.")
print("If Streamlit crashes, the issue is likely:")
print("  1. Memory constraints")
print("  2. Streamlit's serialization of the model")
print("  3. Thread/process conflicts")
print("=" * 60)

"""
Automated diagnosis of mT5 button failure
Simulates the exact button click workflow
"""
import sys
import os
from pathlib import Path
import logging

# Setup
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("=" * 80)
print("AUTOMATED DIAGNOSIS: Reproducing mT5 button click")
print("=" * 80)

# Step 1: Verify environment
print("\n[STEP 1] Verifying Python environment")
print(f"  Python executable: {sys.executable}")
print(f"  Project root: {PROJECT_ROOT}")

try:
    import streamlit
    import google.protobuf
    import transformers
    import torch
    
    print(f"  streamlit: {streamlit.__version__}")
    print(f"  protobuf: {google.protobuf.__version__}")
    print(f"  transformers: {transformers.__version__}")
    print(f"  torch: {torch.__version__}")
    print("  ✓ Environment verified")
except Exception as e:
    print(f"  ✗ Environment check failed: {e}")
    sys.exit(1)

# Step 2: Import app modules
print("\n[STEP 2] Importing application modules")
try:
    from src.preprocessing.pipeline import preprocess_document
    print("  ✓ preprocess_document imported")
    
    from src.summarization.extractive import lead3_summarize
    print("  ✓ Extractive methods imported")
    
    from src.summarization.abstractive import (
        abstractive_summarize_auto,
        load_abstractive_model
    )
    print("  ✓ Abstractive methods imported")
    
except Exception as e:
    print(f"  ✗ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 3: Prepare test document
print("\n[STEP 3] Preparing test document")
try:
    test_file = PROJECT_ROOT / "test_document.txt"
    if not test_file.exists():
        print(f"  ✗ Test file not found: {test_file}")
        sys.exit(1)
    
    print(f"  Test file: {test_file}")
    doc_data = preprocess_document(str(test_file))
    print(f"  ✓ Document preprocessed: {doc_data['num_sentences']} sentences")
    print(f"  Document length: {len(doc_data['text'])} chars")
    
except Exception as e:
    print(f"  ✗ Document preprocessing failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 4: Test extractive method (control)
print("\n[STEP 4] Testing extractive method (control test)")
try:
    import time
    start = time.time()
    summary = lead3_summarize(doc_data['text'], num_sentences=3)
    duration = time.time() - start
    print(f"  ✓ Lead-3 summary generated in {duration:.2f}s")
    print(f"  Summary: {summary[:100]}...")
except Exception as e:
    print(f"  ✗ Extractive method failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 5: Load mT5 model (THIS IS WHERE THE ERROR OCCURS)
print("\n[STEP 5] Loading mT5 model (CRITICAL STEP)")
print("  This simulates what happens when Streamlit's @st.cache_resource runs...")
try:
    print("  Calling load_abstractive_model()...")
    result = load_abstractive_model()
    
    if result is None:
        print("  ✗ load_abstractive_model() returned None")
        sys.exit(1)
    
    tokenizer, model = result
    print(f"  ✓ Model loaded successfully")
    print(f"  Tokenizer type: {type(tokenizer).__name__}")
    print(f"  Model type: {type(model).__name__}")
    
except TypeError as e:
    if "Descriptors cannot be created directly" in str(e):
        print("  ✗ PROTOBUF ERROR (This was supposedly fixed):")
        print(f"     {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    else:
        raise
        
except Exception as e:
    print(f"  ✗ Model loading failed: {type(e).__name__}: {e}")
    print("\n  This is the error that causes the Streamlit crash!")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 6: Generate summary (THIS IS WHAT THE BUTTON DOES)
print("\n[STEP 6] Generating mT5 summary (simulating button click)")
try:
    import time
    print("  Calling abstractive_summarize_auto()...")
    start = time.time()
    
    summary = abstractive_summarize_auto(
        doc_data['text'],
        tokenizer=tokenizer,
        model=model,
        max_output_length=84
    )
    
    duration = time.time() - start
    print(f"  ✓ Summary generated in {duration:.2f}s")
    print(f"  Summary length: {len(summary)} chars")
    print(f"  Summary: {summary}")
    
except Exception as e:
    print(f"  ✗ Summary generation failed: {type(e).__name__}: {e}")
    print("\n  This error would cause Streamlit to crash!")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 7: Final verification
print("\n" + "=" * 80)
print("SUCCESS: All steps completed without crash")
print("=" * 80)
print("\nIf this succeeds but Streamlit still crashes, the issue is:")
print("  1. Streamlit-specific (caching, session state, rerun)")
print("  2. Memory-related (OOM)")
print("  3. Process isolation issue")
print("\nNext step: Run the diagnostic Streamlit app:")
print("  python -m streamlit run app/smartsum_app_diagnostic.py")
print("\nThen upload test_document.txt and click the mT5 button.")
print("Check streamlit_diagnostic.log for the complete error trace.")

"""
Simple direct test of the protobuf fix
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

print("=" * 60)
print("PROTOBUF FIX VERIFICATION TEST")
print("=" * 60)

# Test 1: Check versions
print("\n[TEST 1] Package Versions:")
import streamlit
import google.protobuf
import transformers

print(f"  Streamlit: {streamlit.__version__} (required: 1.29.0)")
print(f"  Protobuf: {google.protobuf.__version__} (required: 3.20.3)")
print(f"  Transformers: {transformers.__version__} (required: 4.30.2)")

assert streamlit.__version__ == "1.29.0"
assert google.protobuf.__version__ == "3.20.3"
assert transformers.__version__ == "4.30.2"
print("  [PASS] All versions correct")

# Test 2: Test the EXACT line that was failing
print("\n[TEST 2] Critical Protobuf Test (tokenizer loading):")
print("  This is where the 'Descriptors cannot be created directly' error occurred...")

try:
    from transformers import MT5Tokenizer
    print("  Loading tokenizer from pretrained model...")
    tokenizer = MT5Tokenizer.from_pretrained("google/mt5-small")
    print("  [PASS] Tokenizer loaded successfully - NO PROTOBUF ERROR!")
    
except TypeError as e:
    if "Descriptors cannot be created directly" in str(e):
        print(f"  [FAIL] PROTOBUF ERROR STILL EXISTS: {e}")
        print("\n  ROOT CAUSE NOT FIXED!")
        sys.exit(1)
    else:
        raise

# Test 3: Verify Streamlit can import without crash
print("\n[TEST 3] Streamlit Import Test:")
try:
    import streamlit as st
    print("  [PASS] Streamlit imported successfully")
except ImportError as e:
    print(f"  [FAIL] Streamlit import error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("SUCCESS: PROTOBUF FIX VERIFIED")
print("=" * 60)
print("\nROOT CAUSE FIXED:")
print("  Problem: protobuf 5.29.6 incompatible with transformers 4.30.2")
print("  Solution: downgraded to protobuf 3.20.3 + streamlit 1.29.0")
print("\nThe mT5 button in Streamlit should now work without crashing!")
print("\nManual test command:")
print("  streamlit run app/smartsum_app.py")

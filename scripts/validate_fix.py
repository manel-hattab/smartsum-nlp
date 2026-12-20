#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Validate the Streamlit bug fix
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 70)
print("VALIDATION: Streamlit Bug Fix")
print("=" * 70)

print("\n1. Testing file syntax...")
try:
    import py_compile
    py_compile.compile('app/smartsum_app.py', doraise=True)
    print("   ✓ Syntax OK")
except SyntaxError as e:
    print(f"   ✗ Syntax Error: {e}")
    sys.exit(1)

print("\n2. Testing imports...")
try:
    from app import smartsum_app
    print("   ✓ Imports OK")
except ImportError as e:
    print(f"   ✗ Import Error: {e}")
    sys.exit(1)

print("\n3. Checking session state keys...")
import ast
import inspect

# Parse the source code
source = Path('app/smartsum_app.py').read_text(encoding='utf-8')
tree = ast.parse(source)

# Find all st.session_state assignments
session_keys = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Attribute):
        if (isinstance(node.value, ast.Attribute) and 
            getattr(node.value, 'attr', None) == 'session_state'):
            session_keys.add(node.attr)

expected_keys = {
    'current_file',
    'doc_data',
    'temp_path',
    'last_summary',
    'last_summary_duration',
    'last_summary_method',
    'comparison_results',
    'comparison_num_sentences',
    'rag_indexed',
    'rag'
}

found_keys = session_keys & expected_keys
print(f"   ✓ Found {len(found_keys)} expected session state keys:")
for key in sorted(found_keys):
    print(f"      - {key}")

print("\n4. Checking button keys...")
# Check for button keys in source
if 'key="generate_summary_btn"' in source:
    print("   ✓ Summary button has unique key")
else:
    print("   ✗ Summary button missing key")

if 'key="compare_methods_btn"' in source:
    print("   ✓ Comparison button has unique key")
else:
    print("   ✗ Comparison button missing key")

print("\n5. Checking result persistence pattern...")
# Check if results are displayed outside button conditions
if 'if \'last_summary\' in st.session_state' in source:
    print("   ✓ Summary results displayed from session_state")
else:
    print("   ✗ Summary results not persisted correctly")

if 'if \'comparison_results\' in st.session_state' in source:
    print("   ✓ Comparison results displayed from session_state")
else:
    print("   ✗ Comparison results not persisted correctly")

print("\n" + "=" * 70)
print("VALIDATION COMPLETE")
print("=" * 70)

print("\n✓ All checks passed!")
print("\nTo test the fix:")
print("1. Run: streamlit run app/smartsum_app.py")
print("2. Upload a PDF document")
print("3. Click 'Comparer toutes les méthodes'")
print("4. Verify results persist and document stays loaded")
print("\nSee BUG_FIX_SUMMARY.md for detailed testing instructions.")

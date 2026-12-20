"""
Verify that the QA tab exists and works in the Streamlit app
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("Verifying QA Tab Setup")
print("=" * 60)

# 1. Check QA imports work
print("\n1. Testing QA imports...")
try:
    from src.qa.rag_pipeline import RAGPipeline
    from src.qa.qa_model import QuestionAnswerer
    from src.qa.retriever import DocumentRetriever
    print("   ✓ All QA modules import successfully")
except ImportError as e:
    print(f"   ✗ Import error: {e}")
    sys.exit(1)

# 2. Check RAG Pipeline can be initialized
print("\n2. Testing RAG Pipeline initialization...")
try:
    rag = RAGPipeline(
        chunk_size=3,
        overlap=1,
        top_k_retrieval=3,
        confidence_threshold=0.1
    )
    print("   ✓ RAG Pipeline initialized successfully")
except Exception as e:
    print(f"   ✗ Initialization error: {e}")
    sys.exit(1)

# 3. Check Streamlit app file for QA tab
print("\n3. Checking Streamlit app for QA tab...")
app_file = PROJECT_ROOT / "app" / "smartsum_app.py"

with open(app_file, 'r', encoding='utf-8') as f:
    app_content = f.read()
    
checks = [
    ('RAG import', 'from src.qa.rag_pipeline import RAGPipeline'),
    ('get_rag_pipeline function', 'def get_rag_pipeline():'),
    ('Three tabs defined', 'tab1, tab2, tab3 = st.tabs'),
    ('QA tab label', '"Question Answering"'),
    ('QA history init', 'qa_history'),
    ('rag_indexed check', 'rag_indexed'),
    ('QA question input', 'qa_question_input'),
    ('Ask button', 'ask_question_btn'),
]

all_passed = True
for name, pattern in checks:
    if pattern in app_content:
        print(f"   ✓ {name}")
    else:
        print(f"   ✗ {name} NOT FOUND")
        all_passed = False

# 4. Check transformers version
print("\n4. Checking package versions...")
try:
    import transformers
    import torch
    print(f"   ✓ transformers: {transformers.__version__}")
    print(f"   ✓ torch: {torch.__version__}")
    
    if transformers.__version__.startswith('4.'):
        print("   ✓ transformers v4.x (compatible with question-answering)")
    else:
        print(f"   ✗ transformers v{transformers.__version__} (needs v4.x)")
        all_passed = False
except ImportError as e:
    print(f"   ✗ Package import error: {e}")
    all_passed = False

print("\n" + "=" * 60)
if all_passed:
    print("✅ ALL CHECKS PASSED - QA Tab should be visible!")
    print("\nTo launch the app:")
    print("   streamlit run app/smartsum_app.py")
else:
    print("❌ SOME CHECKS FAILED - See errors above")
    sys.exit(1)
print("=" * 60)

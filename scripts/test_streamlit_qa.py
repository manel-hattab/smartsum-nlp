"""
Test QA execution mimicking Streamlit flow.
"""
import sys
import traceback
from pathlib import Path

print("=" * 60)
print("Testing QA execution flow (simulating Streamlit)")
print("=" * 60)

# Test imports
print("\n1. Testing imports...")
try:
    from src.qa.rag_pipeline import RAGPipeline
    print("   ✓ RAGPipeline imported")
except Exception as e:
    print(f"   ✗ Failed to import RAGPipeline: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test RAG initialization
print("\n2. Initializing RAG pipeline...")
try:
    rag = RAGPipeline(
        chunk_size=3,
        overlap=1,
        top_k_retrieval=3
    )
    print("   ✓ RAG pipeline created")
except Exception as e:
    print(f"   ✗ Failed to create RAG pipeline: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test document indexing
print("\n3. Indexing test document...")
test_doc_path = "data/Plycopie.pdf"
if not Path(test_doc_path).exists():
    print(f"   ⚠ {test_doc_path} not found, creating test TXT")
    test_doc_path = "test_qa_doc.txt"
    with open(test_doc_path, 'w', encoding='utf-8') as f:
        f.write("""Albert Einstein était un physicien théoricien allemand.
Il est célèbre pour sa théorie de la relativité.
Il a reçu le prix Nobel de physique en 1921.
Einstein est né à Ulm en Allemagne le 14 mars 1879.
Il est décédé à Princeton aux États-Unis le 18 avril 1955.""")
    print(f"   ✓ Created {test_doc_path}")

try:
    rag.index_document(test_doc_path)
    print(f"   ✓ Document indexed: {rag.get_document_stats()['num_sentences']} sentences")
except Exception as e:
    print(f"   ✗ Failed to index document: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test QA model loading (this is where it might fail in Streamlit)
print("\n4. Loading QA model (this is the critical step)...")
try:
    # Force model load
    rag.qa_model.load_model()
    print("   ✓ QA model loaded successfully")
except Exception as e:
    print(f"   ✗ Failed to load QA model: {e}")
    print(f"   Error type: {type(e).__name__}")
    traceback.print_exc()
    sys.exit(1)

# Test answering a question
print("\n5. Answering a test question...")
test_question = "Où est né Einstein ?"
try:
    result = rag.answer_question(test_question, return_context=True)
    print(f"   ✓ Question: {test_question}")
    print(f"   ✓ Answer found: {result['has_answer']}")
    if result['has_answer']:
        print(f"   ✓ Answer: {result['answer']}")
        print(f"   ✓ Confidence: {result['confidence']:.2%}")
    else:
        print(f"   ! Reason: {result['reason']}")
except Exception as e:
    print(f"   ✗ Failed to answer question: {e}")
    print(f"   Error type: {type(e).__name__}")
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ All tests passed - QA should work in Streamlit")
print("=" * 60)

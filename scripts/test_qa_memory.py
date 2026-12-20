"""
Test QA pipeline to identify crash cause
"""
import sys
from pathlib import Path
import psutil

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

process = psutil.Process()

print("=" * 80)
print("QA PIPELINE DIAGNOSTIC TEST")
print("=" * 80)

# Check initial memory
mem1 = process.memory_info().rss / 1024 / 1024
print(f"\n[1] Initial memory: {mem1:.0f}MB")

# Test 1: Import RAG
print("\n[2] Importing RAG pipeline...")
try:
    from src.qa.rag_pipeline import RAGPipeline
    mem2 = process.memory_info().rss / 1024 / 1024
    print(f"  Memory after import: {mem2:.0f}MB (+{mem2-mem1:.0f}MB)")
except Exception as e:
    print(f"  FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Create RAG instance
print("\n[3] Creating RAG pipeline instance...")
try:
    rag = RAGPipeline(
        chunk_size=3,
        overlap=1,
        top_k_retrieval=3,
        confidence_threshold=0.1
    )
    mem3 = process.memory_info().rss / 1024 / 1024
    print(f"  Memory after creation: {mem3:.0f}MB (+{mem3-mem2:.0f}MB)")
except Exception as e:
    print(f"  FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Index document
print("\n[4] Indexing test document...")
test_file = PROJECT_ROOT / "test_document.txt"
if not test_file.exists():
    print(f"  Creating test file...")
    test_file.write_text("La tour Eiffel est à Paris. Elle mesure 330 mètres. Des millions de touristes la visitent chaque année.")

try:
    rag.index_document(str(test_file))
    mem4 = process.memory_info().rss / 1024 / 1024
    print(f"  Memory after indexing: {mem4:.0f}MB (+{mem4-mem3:.0f}MB)")
    print(f"  Document indexed successfully")
except Exception as e:
    print(f"  FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Ask a question (this loads CamemBERT)
print("\n[5] Loading QA model and answering question...")
try:
    result = rag.answer_question("Où est la tour Eiffel ?", return_context=True)
    mem5 = process.memory_info().rss / 1024 / 1024
    print(f"  Memory after QA: {mem5:.0f}MB (+{mem5-mem4:.0f}MB)")
    print(f"  Answer: {result['answer']}")
    print(f"  Confidence: {result['confidence']:.2%}")
except Exception as e:
    print(f"  FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Check total memory with BARThez loaded
print("\n[6] Loading BARThez to test combined memory...")
try:
    from src.summarization.abstractive import load_abstractive_model
    tokenizer, model = load_abstractive_model()
    mem6 = process.memory_info().rss / 1024 / 1024
    print(f"  Memory with both models: {mem6:.0f}MB (+{mem6-mem5:.0f}MB)")
    
    # Check system
    sys_mem = psutil.virtual_memory()
    print(f"\n[SYSTEM]")
    print(f"  Total RAM: {sys_mem.total / 1024 / 1024 / 1024:.1f}GB")
    print(f"  Available RAM: {sys_mem.available / 1024 / 1024 / 1024:.1f}GB")
    print(f"  Used: {sys_mem.percent}%")
    
    if mem6 > 3000:
        print(f"\n⚠️  WARNING: High memory usage ({mem6:.0f}MB)")
        print("  Both models together may cause issues")
    else:
        print(f"\n✓ Memory OK ({mem6:.0f}MB)")
    
except Exception as e:
    print(f"  FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
print("QA PIPELINE TEST COMPLETE")
print("=" * 80)

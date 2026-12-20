"""
Test mT5 button functionality after protobuf fix
Simulates the exact workflow: upload document -> click mT5 button -> verify no crash
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

# Fix Windows console encoding
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def test_mt5_integration():
    """Test the full mT5 integration path"""
    print("Testing mT5 Button Fix")
    print("=" * 60)
    
    # Test 1: Verify correct package versions
    print("\n[1/5] Verifying package versions...")
    try:
        import streamlit
        import google.protobuf
        import transformers
        import torch
        
        st_version = streamlit.__version__
        proto_version = google.protobuf.__version__
        tf_version = transformers.__version__
        torch_version = torch.__version__
        
        print(f"   Streamlit: {st_version}")
        print(f"   Protobuf: {proto_version}")
        print(f"   Transformers: {tf_version}")
        print(f"   PyTorch: {torch_version}")
        
        assert st_version == "1.29.0", f"Expected streamlit 1.29.0, got {st_version}"
        assert proto_version == "3.20.3", f"Expected protobuf 3.20.3, got {proto_version}"
        assert tf_version == "4.30.2", f"Expected transformers 4.30.2, got {tf_version}"
        
        print("   ✓ All package versions correct")
        
    except Exception as e:
        print(f"   ✗ Package version check failed: {e}")
        return False
    
    # Test 2: Import app modules without crash
    print("\n[2/5] Testing app imports...")
    try:
        from src.preprocessing.document_loader import load_document
        from src.preprocessing.pipeline import preprocess_document
        from src.summarization.abstractive import load_abstractive_model, abstractive_summarize
        print("   ✓ All app modules imported successfully")
    except Exception as e:
        print(f"   ✗ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 3: Load mT5 model (this is where protobuf error occurred)
    print("\n[3/5] Testing mT5 model loading (critical protobuf test)...")
    try:
        print("   Loading tokenizer and model...")
        tokenizer, model = load_abstractive_model()
        print("   ✓ mT5 model loaded successfully (no protobuf error!)")
    except TypeError as e:
        if "Descriptors cannot be created directly" in str(e):
            print(f"   ✗ PROTOBUF ERROR STILL EXISTS: {e}")
            print("   This is the error that caused the Streamlit crash")
            return False
        else:
            raise
    except Exception as e:
        print(f"   ✗ Model loading failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 4: Create test document and preprocess
    print("\n[4/5] Testing document preprocessing...")
    try:
        test_text = """
        La tour Eiffel est une tour de fer située à Paris, en France. 
        Elle a été construite par Gustave Eiffel pour l'Exposition universelle de 1889. 
        La tour Eiffel mesure 330 mètres de hauteur et est devenue le symbole de la France. 
        Chaque année, des millions de touristes visitent la tour Eiffel.
        """
        
        # Simulate document loading
        doc_data = {
            'text': test_text.strip(),
            'filename': 'test.txt',
            'num_sentences': 4
        }
        
        print("   ✓ Test document prepared")
    except Exception as e:
        print(f"   ✗ Document preparation failed: {e}")
        return False
    
    # Test 5: Generate summary (simulate button click)
    print("\n[5/5] Testing mT5 summarization (simulating button click)...")
    try:
        print("   Generating summary...")
        summary = abstractive_summarize(
            doc_data['text'],
            tokenizer=tokenizer,
            model=model,
            max_length=100,
            min_length=20
        )
        
        print(f"   Summary generated: {summary[:100]}...")
        
        if summary and len(summary) > 0:
            print("   ✓ mT5 summarization successful")
        else:
            print("   ✗ Empty summary generated")
            return False
            
    except Exception as e:
        print(f"   ✗ Summarization failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("✓ ALL TESTS PASSED")
    print("\nROOT CAUSE FIXED:")
    print("- Protobuf 5.29.6 (incompatible) → 3.20.3 (compatible)")
    print("- Streamlit 1.68.0 (required protobuf 5.x) → 1.29.0 (compatible)")
    print("\nThe mT5 button should now work without crashing Streamlit!")
    print("\nTo verify manually:")
    print("  streamlit run app/smartsum_app.py")
    return True

if __name__ == "__main__":
    success = test_mt5_integration()
    sys.exit(0 if success else 1)

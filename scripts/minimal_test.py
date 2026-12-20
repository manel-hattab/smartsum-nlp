import sys
sys.path.insert(0, '.')

try:
    from transformers import pipeline
    print("1. Import OK")
    
    qa = pipeline("question-answering", model="etalab-ia/camembert-base-squadFR-fquad-piaf", device=-1)
    print("2. Model loaded")
    
    result = qa(question="Qui ?", context="Le chat s'appelle Whiskers.")
    print("3. Result:", result)
    
except Exception as e:
    import traceback
    print("ERROR:", e)
    traceback.print_exc()

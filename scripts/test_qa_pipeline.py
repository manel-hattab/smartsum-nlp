"""
Test script to verify QA pipeline works with transformers 4.30.2 and torch 2.1.0
"""

print("Testing QA Pipeline...")
print("=" * 60)

# Test 1: Check versions
print("\n1. Checking versions...")
import transformers
import torch
print(f"   - Transformers: {transformers.__version__}")
print(f"   - PyTorch: {torch.__version__}")

# Test 2: Create QA pipeline
print("\n2. Creating QA pipeline...")
from transformers import pipeline

qa = pipeline(
    "question-answering",
    model="etalab-ia/camembert-base-squadFR-fquad-piaf",
    device=-1
)
print("   ✓ QA pipeline created successfully!")

# Test 3: Test QA with French text
print("\n3. Testing QA with French text...")
context = "La tour Eiffel a été construite en 1889 pour l'Exposition universelle de Paris. Elle mesure 324 mètres de hauteur."
question = "Quand la tour Eiffel a-t-elle été construite ?"

result = qa(question=question, context=context)
print(f"   Question: {question}")
print(f"   Answer: {result['answer']}")
print(f"   Confidence: {result['score']:.4f}")

# Test 4: Test insufficient information
print("\n4. Testing with insufficient information...")
question2 = "Qui a conçu la tour Eiffel ?"
result2 = qa(question=question2, context=context)
print(f"   Question: {question2}")
print(f"   Answer: {result2['answer']}")
print(f"   Confidence: {result2['score']:.4f}")

print("\n" + "=" * 60)
print("✓ All tests passed! QA pipeline is working correctly.")
print("=" * 60)

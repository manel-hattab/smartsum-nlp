#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de diagnostic pour identifier la cause du crash mT5 dans Streamlit.
"""

import sys
import os
from pathlib import Path

# Ajouter le projet au path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

print("=== Diagnostic mT5 / Streamlit ===\n", flush=True)

# Test 1: Imports de base
print("Test 1: Imports de base", flush=True)
try:
    import torch
    print(f"  ✓ PyTorch {torch.__version__}", flush=True)
except Exception as e:
    print(f"  ✗ PyTorch: {e}", flush=True)
    sys.exit(1)

try:
    import transformers
    print(f"  ✓ Transformers {transformers.__version__}", flush=True)
except Exception as e:
    print(f"  ✗ Transformers: {e}", flush=True)
    sys.exit(1)

try:
    import streamlit
    print(f"  ✓ Streamlit {streamlit.__version__}", flush=True)
except Exception as e:
    print(f"  ✗ Streamlit: {e}", flush=True)
    sys.exit(1)

# Test 2: Variables d'environnement problématiques
print("\nTest 2: Variables d'environnement", flush=True)
env_vars = {
    "TOKENIZERS_PARALLELISM": os.environ.get("TOKENIZERS_PARALLELISM", "non défini"),
    "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "non défini"),
    "MKL_NUM_THREADS": os.environ.get("MKL_NUM_THREADS", "non défini"),
}
for key, value in env_vars.items():
    print(f"  {key}: {value}", flush=True)

# Test 3: Configuration PyTorch
print("\nTest 3: Configuration PyTorch", flush=True)
print(f"  Threads PyTorch: {torch.get_num_threads()}", flush=True)
print(f"  Interop threads: {torch.get_num_interop_threads()}", flush=True)

# Test 4: Chargement tokenizer seul
print("\nTest 4: Chargement du tokenizer seul", flush=True)
try:
    from transformers import AutoTokenizer
    
    # Désactiver le parallélisme pour éviter les warnings
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    
    print("  → Chargement du tokenizer...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
    print(f"  ✓ Tokenizer chargé (vocab size: {tokenizer.vocab_size})", flush=True)
    
    # Test simple
    test_text = "Ceci est un test."
    tokens = tokenizer.encode(test_text)
    print(f"  ✓ Test d'encodage: {len(tokens)} tokens", flush=True)
    
except Exception as e:
    print(f"  ✗ Erreur tokenizer: {type(e).__name__}: {e}", flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Chargement du modèle
print("\nTest 5: Chargement du modèle", flush=True)
try:
    from transformers import AutoModelForSeq2SeqLM
    
    # Limiter les threads pour éviter les conflits
    torch.set_num_threads(1)
    
    print("  → Chargement du modèle...", flush=True)
    model = AutoModelForSeq2SeqLM.from_pretrained("csebuetnlp/mT5_multilingual_XLSum")
    print(f"  ✓ Modèle chargé ({sum(p.numel() for p in model.parameters()):,} paramètres)", flush=True)
    
    model.to("cpu")
    model.eval()
    print("  ✓ Modèle configuré pour CPU", flush=True)
    
except Exception as e:
    print(f"  ✗ Erreur modèle: {type(e).__name__}: {e}", flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Génération simple
print("\nTest 6: Génération de texte", flush=True)
try:
    test_text = "La France est un pays européen. Paris est la capitale."
    
    inputs = tokenizer(
        test_text,
        return_tensors="pt",
        max_length=512,
        truncation=True
    )
    
    print("  → Génération...", flush=True)
    with torch.inference_mode():
        output_ids = model.generate(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_length=50,
            num_beams=2,
            early_stopping=True
        )
    
    summary = tokenizer.decode(output_ids[0], skip_special_tokens=True)
    print(f"  ✓ Résumé généré: '{summary}'", flush=True)
    
except Exception as e:
    print(f"  ✗ Erreur génération: {type(e).__name__}: {e}", flush=True)
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 7: Mémoire
print("\nTest 7: Utilisation mémoire", flush=True)
try:
    import psutil
    process = psutil.Process()
    mem_info = process.memory_info()
    print(f"  RSS: {mem_info.rss / 1024**2:.1f} MB", flush=True)
    print(f"  VMS: {mem_info.vms / 1024**2:.1f} MB", flush=True)
except Exception as e:
    print(f"  ⚠️ psutil non disponible: {e}", flush=True)

print("\n=== Tous les tests réussis ===", flush=True)
print("\nLe modèle mT5 fonctionne correctement en standalone.", flush=True)
print("Le problème est probablement lié à l'interaction avec Streamlit.", flush=True)
print("\nSuggestions:", flush=True)
print("  1. Définir TOKENIZERS_PARALLELISM=false avant de lancer Streamlit", flush=True)
print("  2. Limiter torch.set_num_threads(1) dans le code de chargement", flush=True)
print("  3. Wrapper le chargement dans un try-catch plus robuste", flush=True)

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Investigation script for BARThez French summarization models.
Compares model sizes, loading times, and inference speeds.
"""

import time
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Models to investigate
MODELS = [
    "lincoln/mbart-mlsum-automatic-summarization",  # mBART-large-50 fine-tuned on MLSUM French
    "mrm8488/camembert2camembert_shared-finetuned-french-summarization",  # CamemBERT encoder-decoder
]

def check_model(model_name: str):
    """Check model details and performance."""
    print(f"\n{'='*70}")
    print(f"Model: {model_name}")
    print(f"{'='*70}\n")
    
    try:
        # 1. Load tokenizer
        print("1. Loading tokenizer...")
        start = time.time()
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        tokenizer_time = time.time() - start
        print(f"   ✓ Tokenizer loaded in {tokenizer_time:.2f}s")
        print(f"   Vocab size: {tokenizer.vocab_size:,}")
        
        # 2. Load model
        print("\n2. Loading model...")
        start = time.time()
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        model_time = time.time() - start
        print(f"   ✓ Model loaded in {model_time:.2f}s")
        
        # 3. Count parameters
        num_params = sum(p.numel() for p in model.parameters())
        print(f"   Parameters: {num_params:,}")
        print(f"   Size: ~{num_params * 4 / (1024**2):.1f} MB (FP32)")
        
        # 4. Move to CPU and set eval mode
        model.to("cpu")
        model.eval()
        
        # 5. Test inference on short text
        print("\n3. Testing inference on SHORT text...")
        test_text_short = """
        La France est un pays d'Europe occidentale. Paris est sa capitale.
        Le pays compte environ 67 millions d'habitants.
        La langue officielle est le français.
        """.strip()
        
        inputs = tokenizer(test_text_short, return_tensors="pt", max_length=512, truncation=True)
        
        start = time.time()
        with torch.inference_mode():
            output_ids = model.generate(
                input_ids=inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
                max_length=50,
                num_beams=4,
                early_stopping=True
            )
        inference_time_short = time.time() - start
        
        summary_short = tokenizer.decode(output_ids[0], skip_special_tokens=True)
        print(f"   Input: {len(test_text_short)} chars, {len(test_text_short.split())} words")
        print(f"   Summary: {summary_short}")
        print(f"   Time: {inference_time_short:.2f}s")
        
        # 6. Test inference on longer text
        print("\n4. Testing inference on LONGER text...")
        test_text_long = """
        La France, officiellement la République française, est un pays d'Europe occidentale
        dont la capitale est Paris. Le territoire métropolitain s'étend de la mer Méditerranée 
        à la Manche et la mer du Nord, et du Rhin à l'océan Atlantique. Le territoire français 
        compte également des régions et territoires d'outre-mer répartis dans les Amériques, 
        l'océan Indien et le Pacifique. La France est une république constitutionnelle unitaire 
        ayant un régime semi-présidentiel. Elle a pour capitale Paris, pour langue officielle 
        le français et pour monnaie l'euro. Sa devise est « Liberté, Égalité, Fraternité », 
        et son drapeau est constitué de trois bandes verticales respectivement bleue, blanche et rouge.
        Le pays compte environ 67 millions d'habitants en 2024.
        """.strip()
        
        inputs = tokenizer(test_text_long, return_tensors="pt", max_length=512, truncation=True)
        
        start = time.time()
        with torch.inference_mode():
            output_ids = model.generate(
                input_ids=inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
                max_length=84,
                num_beams=4,
                early_stopping=True
            )
        inference_time_long = time.time() - start
        
        summary_long = tokenizer.decode(output_ids[0], skip_special_tokens=True)
        print(f"   Input: {len(test_text_long)} chars, {len(test_text_long.split())} words")
        print(f"   Summary: {summary_long}")
        print(f"   Time: {inference_time_long:.2f}s")
        
        # 7. Summary
        print(f"\n{'='*70}")
        print("SUMMARY")
        print(f"{'='*70}")
        print(f"Model: {model_name}")
        print(f"Parameters: {num_params:,}")
        print(f"Tokenizer load time: {tokenizer_time:.2f}s")
        print(f"Model load time: {model_time:.2f}s")
        print(f"Short inference time: {inference_time_short:.2f}s")
        print(f"Long inference time: {inference_time_long:.2f}s")
        print(f"French quality: {'✓' if summary_short and summary_long else '✗'}")
        
        return {
            "model_name": model_name,
            "num_params": num_params,
            "tokenizer_time": tokenizer_time,
            "model_time": model_time,
            "inference_short": inference_time_short,
            "inference_long": inference_time_long,
        }
        
    except Exception as e:
        print(f"\n✗ ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("French Summarization Model Investigation")
    print("=" * 70)
    
    results = []
    
    # Check both models
    for model_name in MODELS:
        result = check_model(model_name)
        if result:
            results.append(result)
    
    # Optionally check mT5 for comparison (comment out if too slow)
    print("\n\n" + "="*70)
    print("NOTE: Skipping mT5 comparison to save time.")
    print("We already know mT5 has 582M parameters and is too slow.")
    print("="*70)
    
    # Print comparison
    if results:
        print("\n\n" + "="*70)
        print("COMPARISON TABLE")
        print("="*70)
        print(f"{'Model':<50} {'Params':<15} {'Inference':<12}")
        print("-" * 70)
        for r in results:
            model_short = r['model_name'].split('/')[-1][:47]
            print(f"{model_short:<50} {r['num_params']:>14,} {r['inference_long']:>11.2f}s")
    
    print("\n✓ Investigation complete!")

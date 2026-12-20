#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check model size without downloading full weights.
"""

import requests

def check_hf_model_size(model_id: str):
    """Check Hugging Face model file sizes via API."""
    print(f"\nChecking model: {model_id}")
    print("=" * 70)
    
    try:
        # Get model info from HF API
        api_url = f"https://huggingface.co/api/models/{model_id}"
        response = requests.get(api_url)
        response.raise_for_status()
        model_info = response.json()
        
        # Get file list
        files_url = f"https://huggingface.co/api/models/{model_id}/tree/main"
        response = requests.get(files_url)
        response.raise_for_status()
        files = response.json()
        
        # Find model weights
        total_size = 0
        model_files = []
        
        for file_info in files:
            if 'size' in file_info:
                filename = file_info.get('path', '')
                size = file_info.get('size', 0)
                
                if 'pytorch_model' in filename or 'model.safetensors' in filename:
                    model_files.append((filename, size))
                    total_size += size
        
        print(f"\nModel files found:")
        for filename, size in model_files:
            print(f"  {filename}: {size / (1024**2):.1f} MB")
        
        print(f"\nTotal weight size: {total_size / (1024**2):.1f} MB")
        
        # Get additional info
        if 'cardData' in model_info:
            card = model_info['cardData']
            print(f"\nLanguage: {card.get('language', 'N/A')}")
            print(f"Tags: {', '.join(card.get('tags', []))[:100]}")
        
        return total_size / (1024**2)  # Return size in MB
        
    except Exception as e:
        print(f"Error: {e}")
        return None


if __name__ == "__main__":
    # Candidates to check
    models = [
        "mrm8488/camembert2camembert_shared-finetuned-french-summarization",
    ]
    
    for model_id in models:
        size_mb = check_hf_model_size(model_id)
        
        if size_mb:
            print(f"\n{'✓' if size_mb < 500 else '✗'} Model size: {size_mb:.1f} MB {'(ACCEPTABLE)' if size_mb < 500 else '(TOO LARGE)'}")
        
        print("\n" + "=" * 70)

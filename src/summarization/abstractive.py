
import re
import time
import os
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# BARThez-OrangeSum: French BART model fine-tuned for abstractive summarization
# Memory footprint: ~1.3GB (vs ~5GB for mT5-XLSum)
# Specifically trained on French news articles (Orange summary dataset)
MODEL_NAME = "moussaKam/barthez-orangesum-abstract"

# Le modèle et le tokenizer seront chargés une seule fois.
_tokenizer = None
_model = None


def load_abstractive_model():
    """
    Charge le modèle BARThez-OrangeSum et son tokenizer en mémoire.
    
    BARThez-OrangeSum est un modèle BART français spécialement entraîné
    pour la génération de résumés abstractifs sur des articles français.
    
    Avantages:
    - Modèle léger: ~1.3GB RAM (vs ~5GB pour mT5-XLSum)
    - Entraîné spécifiquement sur du français
    - Bonne qualité de résumés abstractifs
    - Compatible CPU
    
    Configure l'environnement pour éviter les conflits Windows/threading:
    - Désactive le parallélisme des tokenizers
    - Limite les threads PyTorch
    
    Raises:
        Exception: Pour toute erreur de chargement
    """
    global _tokenizer, _model

    if _tokenizer is None or _model is None:
        print("Chargement du modèle BARThez-OrangeSum...", flush=True)
        
        # Configuration de l'environnement pour Windows
        os.environ["TOKENIZERS_PARALLELISM"] = "false"
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)

        try:
            print("  → Chargement du tokenizer...", flush=True)
            _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
            print("  → Tokenizer chargé.", flush=True)
        except Exception as e:
            print(f"  ✗ ERREUR lors du chargement du tokenizer: {type(e).__name__}: {e}", flush=True)
            raise

        try:
            print("  → Chargement du modèle...", flush=True)
            _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
            print("  → Modèle chargé.", flush=True)
        except Exception as e:
            print(f"  ✗ ERREUR lors du chargement du modèle: {type(e).__name__}: {e}", flush=True)
            raise

        try:
            print("  → Configuration du modèle...", flush=True)
            _model.to("cpu")
            _model.eval()
            print("  → Configuration terminée.", flush=True)
        except Exception as e:
            print(f"  ✗ ERREUR lors de la configuration: {type(e).__name__}: {e}", flush=True)
            raise

        print("Modèle BARThez-OrangeSum chargé avec succès.", flush=True)

    return _tokenizer, _model


def abstractive_summarize(
    text: str,
    max_input_length: int = 1024,
    max_output_length: int = 142,
    num_beams: int = 4,
    tokenizer=None,
    model=None
) -> str:
    """
    Génère un résumé abstractif d'un texte français avec BARThez-OrangeSum.

    BARThez-OrangeSum peut traiter jusqu'à 1024 tokens en entrée.
    Les résumés générés sont généralement entre 50-150 tokens.
    
    Args:
        text: Le texte à résumer
        max_input_length: Longueur maximale en tokens (1024 pour BARThez)
        max_output_length: Longueur maximale du résumé (142 par défaut)
        num_beams: Nombre de beams pour la génération (4 recommandé)
        tokenizer: Tokenizer (chargé automatiquement si None)
        model: Modèle (chargé automatiquement si None)
    
    Returns:
        Résumé abstractif du texte
    """
    if not text or not text.strip():
        return ""

    # Utiliser le modèle fourni ou charger le modèle global
    if tokenizer is None or model is None:
        tokenizer, model = load_abstractive_model()

    # Normalisation des espaces et des retours à la ligne
    text = re.sub(r"\s+", " ", text).strip()

    inputs = tokenizer(
        text,
        return_tensors="pt",
        max_length=max_input_length,
        truncation=True
    )

    with torch.inference_mode():
        output_ids = model.generate(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_length=max_output_length,
            num_beams=num_beams,
            no_repeat_ngram_size=3,
            early_stopping=True,
            length_penalty=2.0
        )

    summary = tokenizer.decode(
        output_ids[0],
        skip_special_tokens=True,
        clean_up_tokenization_spaces=True
    )

    return summary.strip()


def chunk_text_by_tokens(
    text: str,
    tokenizer,
    max_tokens: int = 900
) -> list[str]:
    """
    Découpe un texte en chunks qui respectent la limite de tokens.
    
    BARThez-OrangeSum peut traiter jusqu'à 1024 tokens, nous utilisons
    900 par sécurité pour laisser de la marge aux tokens spéciaux.
    
    Stratégie:
    - Divise par phrases pour préserver la cohérence
    - Regroupe les phrases jusqu'à atteindre max_tokens
    - Gère les phrases individuelles trop longues en les tronquant
    - Ne perd jamais de contenu silencieusement
    
    Args:
        text: Le texte à découper
        tokenizer: Le tokenizer à utiliser pour compter les tokens
        max_tokens: Nombre maximum de tokens par chunk (défaut: 900)
    
    Returns:
        Liste de chunks de texte
    """
    if not text or not text.strip():
        return []
    
    # Découper en phrases simples (par ponctuation forte)
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    
    chunks = []
    current_chunk = []
    current_token_count = 0
    
    for sentence in sentences:
        # Compter les tokens de cette phrase
        sentence_tokens = len(tokenizer.encode(sentence, add_special_tokens=False))
        
        # Si une phrase individuelle dépasse max_tokens, la traiter séparément
        if sentence_tokens > max_tokens:
            # Sauvegarder le chunk en cours si non vide
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
                current_token_count = 0
            
            # Découper la phrase longue en mots et créer des chunks
            words = sentence.split()
            temp_chunk = []
            temp_tokens = 0
            
            for word in words:
                word_tokens = len(tokenizer.encode(word, add_special_tokens=False))
                
                if temp_tokens + word_tokens > max_tokens:
                    if temp_chunk:
                        chunks.append(" ".join(temp_chunk))
                    temp_chunk = [word]
                    temp_tokens = word_tokens
                else:
                    temp_chunk.append(word)
                    temp_tokens += word_tokens
            
            # Ajouter le reste
            if temp_chunk:
                chunks.append(" ".join(temp_chunk))
            
            continue
        
        # Si ajouter cette phrase dépasse max_tokens, commencer un nouveau chunk
        if current_token_count + sentence_tokens > max_tokens:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            current_chunk = [sentence]
            current_token_count = sentence_tokens
        else:
            current_chunk.append(sentence)
            current_token_count += sentence_tokens
    
    # Ajouter le dernier chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks


def abstractive_summarize_long(
    text: str,
    max_chunk_tokens: int = 900,
    max_output_length: int = 142,
    num_beams: int = 4,
    tokenizer=None,
    model=None,
    _recursion_depth: int = 0
) -> str:
    """
    Résume un document long en utilisant une approche hiérarchique map-reduce.
    
    Adapté pour BARThez-OrangeSum avec contexte de 1024 tokens.
    
    Processus:
    1. Découpe le document en chunks de max_chunk_tokens
    2. Résume chaque chunk individuellement
    3. Concatène les résumés
    4. Si la concaténation est encore trop longue, répète récursivement
    
    Args:
        text: Le texte à résumer
        max_chunk_tokens: Taille maximale d'un chunk en tokens (900 par défaut)
        max_output_length: Longueur maximale du résumé de sortie
        num_beams: Nombre de beams pour la génération
        tokenizer: Tokenizer (chargé automatiquement si None)
        model: Modèle (chargé automatiquement si None)
        _recursion_depth: Profondeur de récursion (interne)
    
    Returns:
        Résumé du document
    """
    if not text or not text.strip():
        return ""
    
    # Prévenir la récursion infinie
    if _recursion_depth > 10:
        print(f"⚠️ Profondeur de récursion maximale atteinte ({_recursion_depth})", flush=True)
        # Fallback: résumer directement avec truncation
        return abstractive_summarize(
            text,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )
    
    # Charger le modèle si nécessaire
    if tokenizer is None or model is None:
        tokenizer, model = load_abstractive_model()
    
    # Compter les tokens
    token_count = len(tokenizer.encode(text, add_special_tokens=False))
    
    # Si le texte est assez court, résumer directement
    if token_count <= max_chunk_tokens:
        return abstractive_summarize(
            text,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )
    
    # Découper en chunks
    chunks = chunk_text_by_tokens(text, tokenizer, max_tokens=max_chunk_tokens)
    
    if not chunks:
        return ""
    
    num_chunks = len(chunks)
    indent = "  " * _recursion_depth
    
    if _recursion_depth == 0:
        print(f"\n{indent}📄 Document long détecté: {token_count} tokens", flush=True)
        print(f"{indent}🔪 Découpage en {num_chunks} chunks", flush=True)
    else:
        print(f"{indent}↳ Niveau {_recursion_depth}: {num_chunks} chunks", flush=True)
    
    # Résumer chaque chunk
    start_time = time.perf_counter()
    chunk_summaries = []
    
    for i, chunk in enumerate(chunks, 1):
        chunk_summary = abstractive_summarize(
            chunk,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )
        
        if chunk_summary and chunk_summary.strip():
            chunk_summaries.append(chunk_summary)
        
        if _recursion_depth == 0 and i % 5 == 0:
            elapsed = time.perf_counter() - start_time
            print(f"{indent}  ... {i}/{num_chunks} chunks traités ({elapsed:.1f}s)", flush=True)
    
    if _recursion_depth == 0:
        elapsed = time.perf_counter() - start_time
        print(f"{indent}✓ {num_chunks} chunks résumés en {elapsed:.1f}s", flush=True)
    
    # Combiner les résumés
    combined_text = " ".join(chunk_summaries)
    
    if not combined_text.strip():
        return ""
    
    # Vérifier si le résumé combiné est encore trop long
    combined_tokens = len(tokenizer.encode(combined_text, add_special_tokens=False))
    
    if combined_tokens > max_chunk_tokens:
        # Résumer récursivement
        if _recursion_depth == 0:
            print(f"{indent}🔄 Résumés combinés trop longs ({combined_tokens} tokens), résumé récursif...", flush=True)
        
        return abstractive_summarize_long(
            combined_text,
            max_chunk_tokens=max_chunk_tokens,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model,
            _recursion_depth=_recursion_depth + 1
        )
    else:
        # Résumé final
        if _recursion_depth == 0:
            print(f"{indent}📝 Génération du résumé final...", flush=True)
        
        final_summary = abstractive_summarize(
            combined_text,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )
        
        return final_summary


def abstractive_summarize_auto(
    text: str,
    max_output_length: int = 142,
    num_beams: int = 4,
    tokenizer=None,
    model=None
) -> str:
    """
    Résume un texte en choisissant automatiquement la stratégie appropriée.
    
    Adapté pour BARThez-OrangeSum (contexte de 1024 tokens):
    - Documents courts (≤900 tokens): résumé direct
    - Documents longs (>900 tokens): résumé hiérarchique map-reduce
    
    Cette fonction est le point d'entrée recommandé pour résumer des documents
    de longueur inconnue.
    
    Args:
        text: Le texte à résumer
        max_output_length: Longueur maximale du résumé (142 par défaut)
        num_beams: Nombre de beams pour la génération
        tokenizer: Tokenizer (chargé automatiquement si None)
        model: Modèle (chargé automatiquement si None)
    
    Returns:
        Résumé du document
    """
    if not text or not text.strip():
        return ""
    
    # Charger le modèle si nécessaire
    if tokenizer is None or model is None:
        tokenizer, model = load_abstractive_model()
    
    # Compter les tokens
    token_count = len(tokenizer.encode(text, add_special_tokens=False))
    
    # Choisir la stratégie
    if token_count <= 900:
        # Document court: résumé direct
        return abstractive_summarize(
            text,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )
    else:
        # Document long: résumé hiérarchique
        return abstractive_summarize_long(
            text,
            max_chunk_tokens=900,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )

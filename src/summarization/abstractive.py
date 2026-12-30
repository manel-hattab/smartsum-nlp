
import os
import re
import time

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


# ============================================================
# Configuration du modèle BARThez
# ============================================================

MODEL_NAME = "moussaKam/barthez-orangesum-abstract"

_tokenizer = None
_model = None


# ============================================================
# Chargement du modèle
# ============================================================

def load_abstractive_model():
    """
    Charge le modèle BARThez une seule fois en mémoire.
    Le modèle fonctionne sur CPU.
    """
    global _tokenizer, _model

    if _tokenizer is not None and _model is not None:
        return _tokenizer, _model

    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    torch.set_num_threads(1)

    print("Chargement du modèle BARThez...", flush=True)

    _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    _model.to("cpu")
    _model.eval()

    print("Modèle BARThez chargé.", flush=True)

    return _tokenizer, _model


# ============================================================
# Résumé d'un texte court
# ============================================================

def abstractive_summarize(
    text: str,
    max_input_length: int = 1024,
    max_output_length: int = 142,
    num_beams: int = 4,
    tokenizer=None,
    model=None
) -> str:
    """
    Génère un résumé abstrait avec BARThez.
    """

    if not text or not text.strip():
        return ""

    if tokenizer is None or model is None:
        tokenizer, model = load_abstractive_model()

    # Nettoyage du texte
    text = re.sub(r"\s+", " ", text).strip()

    # Tokenisation
    inputs = tokenizer(
        text,
        return_tensors="pt",
        max_length=max_input_length,
        truncation=True
    )

    inputs = {
        key: value.to("cpu")
        for key, value in inputs.items()
    }

    # Génération du résumé
    with torch.no_grad():
        summary_ids = model.generate(
            **inputs,
            max_length=max_output_length,
            num_beams=num_beams,
            no_repeat_ngram_size=3,
            early_stopping=True,
            length_penalty=2.0
        )

    summary = tokenizer.decode(
        summary_ids[0],
        skip_special_tokens=True
    )

    return summary.strip()


# ============================================================
# Découpage du document en chunks
# ============================================================

def chunk_text_by_tokens(
    text: str,
    tokenizer,
    max_tokens: int = 500
):
    """
    Découpe un document en morceaux de taille limitée.
    Essaie de respecter les limites des phrases.
    """

    if not text or not text.strip():
        return []

    # Nettoyage léger
    text = re.sub(r"\s+", " ", text).strip()

    # Découpage en phrases
    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    chunks = []
    current_chunk = []
    current_tokens = 0

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        sentence_tokens = len(
            tokenizer.encode(
                sentence,
                add_special_tokens=False
            )
        )

        # Une phrase dépasse seule la limite
        if sentence_tokens > max_tokens:

            # Ajouter le chunk courant
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
                current_tokens = 0

            words = sentence.split()
            sub_chunk = []
            sub_chunk_tokens = 0

            for word in words:

                word_tokens = len(
                    tokenizer.encode(
                        word,
                        add_special_tokens=False
                    )
                )

                if (
                    sub_chunk
                    and sub_chunk_tokens + word_tokens > max_tokens
                ):
                    chunks.append(" ".join(sub_chunk))
                    sub_chunk = []
                    sub_chunk_tokens = 0

                sub_chunk.append(word)
                sub_chunk_tokens += word_tokens

            if sub_chunk:
                chunks.append(" ".join(sub_chunk))

            continue

        # Ajouter la phrase au chunk courant
        if (
            current_chunk
            and current_tokens + sentence_tokens > max_tokens
        ):
            chunks.append(" ".join(current_chunk))
            current_chunk = []
            current_tokens = 0

        current_chunk.append(sentence)
        current_tokens += sentence_tokens

    # Dernier chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


# ============================================================
# Résumé des documents longs
# ============================================================

def abstractive_summarize_long(
    text: str,
    max_chunk_tokens: int = 500,
    max_output_length: int = 142,
    num_beams: int = 4,
    tokenizer=None,
    model=None,
    _recursion_depth: int = 0
) -> str:
    """
    Résumé hiérarchique des documents longs.

    1. Découpe le document en chunks.
    2. Résume chaque chunk individuellement.
    3. Assemble les résumés sans seconde compression.

    Cette stratégie permet de conserver davantage
    d'informations provenant des différentes parties.
    """

    if not text or not text.strip():
        return ""

    if tokenizer is None or model is None:
        tokenizer, model = load_abstractive_model()

    token_count = len(
        tokenizer.encode(
            text,
            add_special_tokens=False
        )
    )

    chunks = chunk_text_by_tokens(
        text,
        tokenizer,
        max_tokens=max_chunk_tokens
    )

    if not chunks:
        return ""

    print(
        f"\nDocument : {token_count} tokens",
        flush=True
    )

    print(
        f"Découpage en {len(chunks)} chunks",
        flush=True
    )

    start_time = time.perf_counter()

    chunk_summaries = []

    for i, chunk in enumerate(chunks, 1):

        print(
            f"Résumé du chunk {i}/{len(chunks)}...",
            flush=True
        )

        chunk_summary = abstractive_summarize(
            chunk,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )

        if chunk_summary and chunk_summary.strip():
            chunk_summaries.append(chunk_summary.strip())

    elapsed = time.perf_counter() - start_time

    print(
        f"{len(chunk_summaries)} chunks résumés "
        f"en {elapsed:.1f}s",
        flush=True
    )

    # IMPORTANT :
    # On assemble directement les résumés.
    # Pas de deuxième appel au modèle pour les compresser.
    final_summary = "\n\n".join(chunk_summaries)

    return final_summary.strip()


# ============================================================
# Résumé automatique : court ou long document
# ============================================================

def abstractive_summarize_auto(
    text: str,
    max_output_length: int = 142,
    num_beams: int = 4,
    tokenizer=None,
    model=None
) -> str:
    """
    Choisit automatiquement la stratégie selon
    la longueur du document.
    """

    if not text or not text.strip():
        return ""

    if tokenizer is None or model is None:
        tokenizer, model = load_abstractive_model()

    token_count = len(
        tokenizer.encode(
            text,
            add_special_tokens=False
        )
    )

    print(
        f"Nombre de tokens du document : {token_count}",
        flush=True
    )

    # Document court
    if token_count <= 500:

        print(
            "Document court : résumé direct.",
            flush=True
        )

        return abstractive_summarize(
            text,
            max_input_length=1024,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )

    # Document long
    else:

        print(
            "Document long : résumé par chunks.",
            flush=True
        )

        return abstractive_summarize_long(
            text,
            max_chunk_tokens=500,
            max_output_length=max_output_length,
            num_beams=num_beams,
            tokenizer=tokenizer,
            model=model
        )

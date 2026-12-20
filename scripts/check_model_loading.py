
import time
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_NAME = "csebuetnlp/mT5_multilingual_XLSum"

print("1. Début du test", flush=True)

start = time.perf_counter()

print("2. Chargement du tokenizer...", flush=True)
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
print("Tokenizer chargé.", flush=True)

print("3. Chargement du modèle...", flush=True)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
print("Modèle chargé.", flush=True)

model.to("cpu")
model.eval()

print("4. Test de génération...", flush=True)

text = "La recherche scientifique permet de développer les connaissances."

inputs = tokenizer(text, return_tensors="pt", max_length=512, truncation=True)

outputs = model.generate(
    **inputs,
    max_length=84,
    num_beams=4,
    no_repeat_ngram_size=2
)

print("Résumé :", tokenizer.decode(outputs[0], skip_special_tokens=True))
print(f"Temps total : {time.perf_counter() - start:.2f} secondes")
print("TEST TERMINÉ AVEC SUCCÈS")

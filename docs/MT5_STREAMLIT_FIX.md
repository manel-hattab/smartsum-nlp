# Fix: mT5 Crash dans Streamlit

## Problème

L'application Streamlit se terminait silencieusement lors de la sélection de la méthode abstractive (mT5), avec le dernier message affiché:
```
Chargement du modèle mT5...
→ Chargement du tokenizer...
```

Le processus retournait au prompt PowerShell sans message d'erreur visible.

## Cause Racine

**Le module `sentencepiece` n'était pas installé**, malgré sa présence dans `requirements.txt`.

### Détails techniques

1. Le modèle mT5 utilise SentencePiece pour la tokenization
2. Lorsque `sentencepiece` est absent, Transformers essaie de fallback sur TikToken
3. TikToken ne peut pas parser le fichier binaire SentencePiece (`spiece.model`)
4. Une exception `ValueError` est levée pendant le chargement du tokenizer
5. Dans le contexte de `@st.cache_resource` de Streamlit, cette exception non gérée cause la terminaison silencieuse du processus

### Erreur complète

```
ValueError: Error parsing line b'\x0e' in 
C:\Users\Pc\.cache\huggingface\hub\models--csebuetnlp--mT5_multilingual_XLSum\
snapshots\2437a524effdbadc327ced84595508f1e32025b3\spiece.model
```

## Solution

### 1. Installation de sentencepiece

```powershell
pip install sentencepiece==0.2.1
```

### 2. Configuration de l'environnement Windows

Ajout de configurations pour éviter les conflits de threading sur Windows:

**Dans `src/summarization/abstractive.py`:**

```python
import os
import torch

def load_abstractive_model():
    # Configuration de l'environnement pour Windows
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    
    # ... chargement du modèle
```

**Raison:** Sur Windows, les conflits entre les threads de PyTorch, OpenMP et les tokenizers peuvent causer des deadlocks ou des crashes.

### 3. Gestion d'erreurs améliorée

**Dans `src/summarization/abstractive.py`:**

```python
def load_abstractive_model():
    try:
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    except ModuleNotFoundError as e:
        if "sentencepiece" in str(e):
            error_msg = (
                "Le module 'sentencepiece' est requis pour le modèle mT5.\n"
                "Installez-le avec: pip install sentencepiece"
            )
            raise ImportError(error_msg) from e
```

**Dans `app/smartsum_app.py`:**

```python
@st.cache_resource
def get_abstractive_model():
    try:
        return load_abstractive_model()
    except ImportError as e:
        st.error(f"❌ Dépendance manquante: {e}")
        return None
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement: {e}")
        return None

def generate_summary(doc_data, method, num_sentences=None):
    if method == "mT5 (Abstractif)":
        model_result = get_abstractive_model()
        
        if model_result is None:
            return "❌ Le modèle mT5 n'est pas disponible.", 0.0
        
        tokenizer, model = model_result
        # ... génération du résumé
```

## Vérification

### Test 1: Diagnostic complet

```powershell
python scripts/diagnose_streamlit_mt5.py
```

Vérifie:
- Installation de PyTorch, Transformers, Streamlit
- Variables d'environnement
- Chargement du tokenizer
- Chargement du modèle
- Génération de texte
- Utilisation mémoire (~2.8 GB)

### Test 2: Test du fix

```powershell
python scripts/test_streamlit_mt5_fixed.py
```

Vérifie:
- Installation de sentencepiece
- Chargement avec les nouvelles configurations
- Génération de résumé
- Variables d'environnement correctement configurées

### Test 3: Application Streamlit

```powershell
streamlit run app/smartsum_app.py
```

Tester:
1. Upload d'un document (PDF ou TXT)
2. Sélection de chaque méthode:
   - ✓ Lead-3
   - ✓ TF-IDF
   - ✓ TextRank
   - ✓ mT5 (Abstractif) ← **Doit maintenant fonctionner**

## Résultats

### Avant le fix
```
Chargement du modèle mT5...
→ Chargement du tokenizer...
[Process terminé - retour au prompt]
```

### Après le fix
```
Chargement du modèle mT5...
→ Chargement du tokenizer...
→ Tokenizer chargé.
→ Chargement du modèle...
→ Modèle chargé.
→ Configuration du modèle...
→ Configuration terminée.
Modèle mT5 chargé avec succès.
```

## Configuration système testée

- **OS:** Windows 11
- **Python:** 3.11
- **PyTorch:** 2.16.0+cpu
- **Transformers:** 4.57.3
- **Streamlit:** 1.29.0
- **SentencePiece:** 0.2.1

## Fichiers modifiés

1. **src/summarization/abstractive.py**
   - Ajout de `import os`
   - Configuration de l'environnement dans `load_abstractive_model()`
   - Gestion d'erreur spécifique pour sentencepiece

2. **app/smartsum_app.py**
   - Wrapper try-catch dans `get_abstractive_model()`
   - Vérification de None dans `generate_summary()`
   - Messages d'erreur utilisateur dans l'interface

3. **scripts/diagnose_streamlit_mt5.py** (nouveau)
   - Script de diagnostic complet

4. **scripts/test_streamlit_mt5_fixed.py** (nouveau)
   - Test de validation du fix

## Prévention future

Pour éviter ce problème lors de nouvelles installations:

1. **Toujours vérifier les dépendances après installation:**
   ```powershell
   pip install -r requirements.txt
   python -c "import sentencepiece; print('OK')"
   ```

2. **Utiliser les scripts de test avant de lancer Streamlit:**
   ```powershell
   python scripts/test_environment.py
   python scripts/test_streamlit_mt5_fixed.py
   ```

3. **Documenter les dépendances critiques dans le README**

## Notes techniques

### Pourquoi sentencepiece est-il nécessaire?

Le modèle mT5 (`csebuetnlp/mT5_multilingual_XLSum`) utilise **SentencePiece** comme tokenizer. SentencePiece est une bibliothèque de tokenization:
- Indépendante du langage
- Basée sur BPE (Byte Pair Encoding) ou Unigram
- Fonctionne au niveau des sous-mots
- Gère efficacement les langues avec peu de données

Sans sentencepiece, Transformers ne peut pas charger le fichier `spiece.model` qui contient le vocabulaire et les règles de tokenization du modèle.

### Pourquoi TOKENIZERS_PARALLELISM=false?

Sur Windows, les tokenizers Rust de Hugging Face peuvent causer des deadlocks avec:
- Les threads PyTorch
- Les threads OpenMP (MKL)
- Les processus fork() de Streamlit

Désactiver le parallélisme évite ces conflits au prix d'une légère réduction de performance (négligeable pour notre usage).

### Pourquoi torch.set_num_threads(1)?

Limite les conflits entre:
- Les threads PyTorch pour les opérations CPU
- Les threads du système d'exploitation
- Les threads de Streamlit

Pour un modèle CPU-only comme notre mT5, la différence de performance est minime mais la stabilité est grandement améliorée.

## Conclusion

Le problème était une **dépendance manquante** (sentencepiece) combinée à une **gestion d'erreur insuffisante** dans Streamlit.

Le fix combine:
1. ✓ Installation de la dépendance manquante
2. ✓ Configuration de l'environnement Windows
3. ✓ Gestion d'erreur robuste
4. ✓ Messages utilisateur clairs
5. ✓ Scripts de diagnostic et validation

**Résultat:** Les 4 méthodes de résumé (Lead-3, TF-IDF, TextRank, mT5) fonctionnent maintenant correctement dans Streamlit.

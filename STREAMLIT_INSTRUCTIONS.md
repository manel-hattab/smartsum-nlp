# SmartSum - Instructions d'utilisation

## Lancement de l'application

Pour démarrer l'application Streamlit:

```powershell
streamlit run app/smartsum_app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse: **http://localhost:8501**

## Fonctionnalités

### 1. Upload de document
- Formats acceptés: **PDF** et **TXT**
- Langues supportées: **Français** (optimisé)
- Cliquez sur "Browse files" ou glissez-déposez votre fichier

### 2. Résumé automatique

Quatre méthodes disponibles:

#### Méthodes extractives (rapides)
- **Lead-3**: Sélectionne les premières phrases
- **TF-IDF**: Basé sur la fréquence des termes
- **TextRank**: Algorithme de graphe

#### Méthode abstractive (plus lente, génère du nouveau texte)
- **mT5**: Modèle Transformer multilingue

**Options:**
- Nombre de phrases (pour extractives): 3, 5, 7
- Longueur automatique pour mT5

### 3. Question Answering (RAG)

Posez des questions sur votre document en français:
- Le système retrouve les passages pertinents
- Génère une réponse basée sur le contenu
- Affiche le score de confiance
- Montre les passages sources utilisés

**Exemple de questions:**
- "Quel est le sujet principal du document?"
- "Qui est l'auteur?"
- "Quelles sont les conclusions?"

## Dépannage

### Le modèle mT5 ne charge pas

Si vous voyez un message d'erreur avec mT5:

1. Vérifiez que `sentencepiece` est installé:
   ```powershell
   pip install sentencepiece==0.2.1
   ```

2. Exécutez le test de diagnostic:
   ```powershell
   python scripts/test_streamlit_mt5_fixed.py
   ```

3. Si le problème persiste, consultez `docs/MT5_STREAMLIT_FIX.md`

### L'application est lente

**C'est normal pour mT5:**
- Le modèle fait ~582M de paramètres
- Chargement initial: 10-30 secondes
- Résumé: 2-5 secondes pour documents courts, 1-15 minutes pour longs documents
- **Utilisez les méthodes extractives pour des résultats rapides**

### Mémoire insuffisante

Le modèle mT5 nécessite ~2.8 GB de RAM:
- Si votre système a moins de 8 GB de RAM, utilisez les méthodes extractives
- Fermez les autres applications gourmandes en mémoire

## Architecture de l'application

```
SmartSum/
├── app/
│   └── smartsum_app.py          ← Application Streamlit principale
├── src/
│   ├── preprocessing/           ← Chargement et nettoyage de documents
│   ├── summarization/
│   │   ├── extractive.py        ← Lead-3, TF-IDF, TextRank
│   │   └── abstractive.py       ← mT5
│   ├── qa/
│   │   └── rag_pipeline.py      ← Question Answering (RAG)
│   └── evaluation/
│       └── rouge_evaluator.py   ← Métriques ROUGE
├── data/                        ← Vos documents
├── docs/                        ← Documentation
└── scripts/                     ← Scripts de test et diagnostic
```

## Performance

### Extractives (Lead-3, TF-IDF, TextRank)
- **Vitesse:** < 1 seconde
- **Mémoire:** ~100 MB
- **Qualité:** Bonne pour préservation d'information

### Abstractif (mT5)
- **Vitesse:** 2-5 secondes (court), 1-15 min (long)
- **Mémoire:** ~2.8 GB
- **Qualité:** Peut reformuler et synthétiser

### Question Answering (RAG)
- **Vitesse:** 1-3 secondes par question
- **Mémoire:** ~1.5 GB
- **Qualité:** Excellente pour recherche d'information spécifique

## Métriques d'évaluation

Les résultats d'évaluation sur XL-Sum français (300 documents):

| Méthode | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---------|---------|---------|---------|
| Lead-3 | 25.07 | 10.80 | 20.95 |
| TF-IDF | 20.47 | 7.41 | 16.47 |
| TextRank | 18.76 | 6.42 | 15.08 |
| mT5 | 29.84 | 12.63 | 24.72 |

**mT5 est la meilleure méthode en termes de qualité**, mais aussi la plus lente.

## Tests disponibles

Avant de lancer l'application, vous pouvez exécuter:

```powershell
# Test de l'environnement complet
python scripts/test_environment.py

# Test spécifique mT5
python scripts/test_streamlit_mt5_fixed.py

# Test sur un document réel
python scripts/test_extractive_real_document.py

# Suite de tests complète
pytest tests/ -v
```

## Support

Pour plus d'informations:
- **Configuration:** `docs/SETUP.md`
- **Fix mT5:** `docs/MT5_STREAMLIT_FIX.md`
- **Expériences:** `docs/experiments.md`
- **Données:** `docs/data_card.md`

---

**Projet NLP - Résumé automatique et QA pour documents français**

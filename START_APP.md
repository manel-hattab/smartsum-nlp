# SmartSum - Comment lancer l'application

## ✅ Vérification des dépendances

Toutes les dépendances sont maintenant installées:
- ✓ sentencepiece (pour mT5)
- ✓ spacy
- ✓ fr_core_news_md (modèle français)
- ✓ PyMuPDF (lecture PDF)
- ✓ torch, transformers (modèles mT5 et CamemBERT)
- ✓ streamlit (interface web)

## 🚀 Lancer l'application

Dans votre terminal PowerShell, dans le dossier du projet:

```powershell
streamlit run app/smartsum_app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse:
**http://localhost:8501**

## 📋 Utilisation

### 1. Upload de document
- Cliquez sur **"Browse files"** dans la barre latérale
- Sélectionnez un fichier **PDF** ou **TXT** en français
- Le document sera automatiquement prétraité

### 2. Résumé automatique

#### Méthodes extractives (rapides)
- **Lead-3**: Première phrases du document
- **TF-IDF**: Basé sur l'importance statistique des mots
- **TextRank**: Algorithme de graphe

#### Méthode abstractive (plus lente)
- **mT5 (Abstractif)**: Génération de nouveau texte (meilleure qualité)

Choisissez:
- Le nombre de phrases (3, 5, ou 7) pour les méthodes extractives
- mT5 adapte automatiquement la longueur

Cliquez sur **"Générer le résumé"**

### 3. Question Answering (RAG)

Après avoir uploadé un document, vous pouvez:
- Poser des questions en français dans la zone de texte
- Le système recherche les passages pertinents
- Génère une réponse basée sur le contenu du document
- Affiche le score de confiance et les passages sources

**Exemples de questions:**
- "Quel est le sujet principal?"
- "Qui est mentionné dans ce document?"
- "Quelles sont les conclusions?"

## ⏱️ Performance

| Méthode | Temps | Mémoire | Qualité |
|---------|-------|---------|---------|
| Lead-3 | < 1s | ~100 MB | Bonne |
| TF-IDF | < 1s | ~100 MB | Bonne |
| TextRank | < 1s | ~100 MB | Bonne |
| mT5 (court) | 2-5s | ~2.8 GB | **Excellente** |
| mT5 (long) | 1-15 min | ~2.8 GB | **Excellente** |
| RAG (question) | 1-3s | ~1.5 GB | Très bonne |

**Note:** Le premier chargement de mT5 prend 10-30 secondes (téléchargement du modèle).

## 🔧 Dépannage

### L'application ne démarre pas

1. **Vérifiez que toutes les dépendances sont installées:**
   ```powershell
   python scripts/test_streamlit_mt5_fixed.py
   ```

2. **Si un module est manquant, installez-le:**
   ```powershell
   pip install -r requirements.txt
   python -m spacy download fr_core_news_md
   ```

### Le modèle mT5 ne charge pas

1. **Vérifiez que sentencepiece est installé:**
   ```powershell
   python -c "import sentencepiece; print('OK')"
   ```

2. **Si absent, installez-le:**
   ```powershell
   pip install sentencepiece==0.2.1
   ```

3. **Testez le chargement:**
   ```powershell
   python scripts/test_streamlit_mt5_fixed.py
   ```

### L'application est trop lente

- **Utilisez les méthodes extractives** (Lead-3, TF-IDF, TextRank) pour des résultats instantanés
- **mT5 est lent** (normal sur CPU, 582M de paramètres)
- **Fermez les autres applications** pour libérer de la mémoire

### Erreur de connexion dans le navigateur

1. **Arrêtez Streamlit** (Ctrl+C dans le terminal)
2. **Relancez:**
   ```powershell
   streamlit run app/smartsum_app.py
   ```
3. **Si le port 8501 est occupé, utilisez un autre port:**
   ```powershell
   streamlit run app/smartsum_app.py --server.port 8502
   ```

## 📊 Exemple d'utilisation

### Document court (< 500 mots)
1. Upload: `data/sample.txt`
2. Méthode: **Lead-3** ou **mT5**
3. Temps: < 5 secondes

### Document long (> 2000 mots)
1. Upload: `data/Plycopie.pdf`
2. Méthode: **TF-IDF** (rapide) ou **mT5** (qualité)
3. Temps: 1-15 minutes pour mT5

### Question Answering
1. Upload: `data/Plycopie.pdf`
2. Question: "De quoi parle ce document?"
3. Temps: 1-3 secondes

## 📁 Fichiers d'exemple

Vous pouvez tester avec:
- `data/Plycopie.pdf` - Document académique français (88 pages)
- Vos propres fichiers PDF ou TXT en français

## 🛑 Arrêter l'application

Dans le terminal où Stream lit tourne, appuyez sur **Ctrl+C**

## 🔗 Liens utiles

- **Documentation technique:** `docs/MT5_STREAMLIT_FIX.md`
- **Configuration:** `docs/SETUP.md`
- **Expériences:** `docs/experiments.md`
- **Résumé du fix:** `FIX_SUMMARY.md`

## 💡 Conseils

1. **Premier lancement:** Le téléchargement des modèles peut prendre quelques minutes
2. **Mémoire:** Minimum 8 GB de RAM recommandé pour mT5
3. **Documents longs:** Préférez TF-IDF ou TextRank pour la rapidité
4. **Meilleure qualité:** Utilisez mT5 malgré le temps de calcul
5. **Questions complexes:** Le RAG fonctionne mieux avec des questions précises

## ✅ Statut du projet

- ✓ **Résumé extractif:** Lead-3, TF-IDF, TextRank (fonctionnels)
- ✓ **Résumé abstractif:** mT5 (fonctionnel après fix)
- ✓ **Question Answering:** RAG avec CamemBERT (fonctionnel)
- ✓ **Interface web:** Streamlit (fonctionnelle)
- ✓ **Tests:** 15/15 tests unitaires passent
- ✓ **Documentation:** Complète

**Le projet est 100% opérationnel!**

---

**Pour lancer l'app maintenant:**
```powershell
streamlit run app/smartsum_app.py
```

**Bon résumé! 📄✨**

# 🚀 Prochaines Étapes - SmartSum NLP

**Date** : 2026-12-19  
**État actuel** : Phases 1-4 complètes, Phase 3 simplifiée  
**Progression** : ~50%

---

## ✅ Ce qui est TERMINÉ

### Phase 1 : Environnement ✅
- Python 3.11.9 + venv
- Git configuré
- Structure projet
- Dépendances installées

### Phase 2 : Données et protocole ✅
- Corpus XL-Sum intégré
- Data card complète
- Lead-3 baseline : ROUGE-1=0.2370
- Évaluation sur 1,086 articles

### Phase 3 : Extraction texte ✅
- `load_document()` : PDF/TXT + suppression en-têtes
- `clean_text()` : Nettoyage intelligent
- `split_sentences()` : **Simplifié** (spaCy seul, sans fusion)
- `pipeline.py` : Orchestration complète
- 15 tests unitaires (100% réussite)

### Phase 4 : Baselines extractives ✅
- Lead-3, TF-IDF, TextRank implémentés
- Évaluations ROUGE complètes
- Rapport comparatif détaillé
- **Test sur PDF réel** : TF-IDF > TextRank >> Lead-3

---

## 📋 Ce qui RESTE

### Phase 5 : Résumé abstractif ⬜
**Objectif** : Implémenter modèle BARThez/mT5

**Étapes** :
1. Choisir le modèle (BARThez recommandé pour français)
2. Implémenter découpage + map-reduce (documents longs)
3. Tester sur CPU (un document)
4. Évaluer sur Kaggle GPU (corpus complet)
5. Comparer avec extractif

**Fichiers à créer** :
- `src/summarization/abstractive.py`
- `scripts/evaluate_abstractive.py`
- `tests/test_abstractive.py`
- `docs/abstractive_results.md`

**Estimation** : 1-2 jours

---

### Phase 6 : Évaluation des résumés ⬜
**Objectif** : ROUGE + évaluation humaine

**Étapes** :
1. ROUGE sur jeu de test (extractif vs abstractif)
2. Évaluation humaine (20-30 résumés)
   - Grille : Fidélité, Couverture, Lisibilité (1-5)
3. Analyse d'erreurs
   - Catégorisation des erreurs
   - Exemples et causes
4. Rapport final de comparaison

**Fichiers à créer** :
- `scripts/compare_methods.py`
- `docs/human_evaluation_guide.md`
- `docs/error_analysis.md`
- `docs/final_comparison_report.md`

**Estimation** : 2-3 jours

---

### Phase 7 : Questions-réponses ⬜
**Objectif** : Chat Q&A sur le document

**Étapes** :
1. Baseline BM25 (recherche lexicale)
2. Embeddings multilingues + FAISS
3. Modèle QA français (CamemBERT)
4. Seuil "information non trouvée"
5. Jeu de 30 questions avec réponse + 15 sans

**Fichiers à créer** :
- `src/qa/retriever.py`
- `src/qa/qa_model.py`
- `scripts/evaluate_qa.py`
- `tests/test_qa.py`
- `docs/qa_results.md`

**Estimation** : 3-4 jours

---

### Phase 8 : Interface Streamlit ⬜
**Objectif** : Application web interactive

**Fonctionnalités** :
1. Upload PDF/TXT
2. Choix méthode (Lead-3, TF-IDF, TextRank, BARThez)
3. Choix longueur résumé (curseur)
4. Affichage 2 résumés côte à côte
5. Chat Q&A sur le document
6. Export résumé (TXT/PDF)

**Fichiers à créer** :
- `app/streamlit_app.py`
- `app/utils.py`
- `app/config.py`
- `docs/app_user_guide.md`

**Estimation** : 2-3 jours

---

### Phase 9 : Finalisation ⬜
**Objectif** : Documentation et reproductibilité

**Étapes** :
1. README complet (installation, usage, reproduction)
2. Rapport final (8-15 pages)
   - Méthodologie
   - Résultats
   - Éthique et limites
   - Déclaration usage IA
3. Diapositives soutenance (20 min)
4. Test environnement vierge
5. Journal des modèles (versions, graines)

**Fichiers à créer/mettre à jour** :
- `README.md` (compléter)
- `docs/final_report.pdf`
- `docs/presentation.pptx`
- `docs/model_registry.md`
- `docs/ethics_statement.md`

**Estimation** : 2-3 jours

---

## 🎯 Priorités Immédiates

### Option A : Continuer linéairement (recommandé)
```
Phase 5 → Phase 6 → Phase 7 → Phase 8 → Phase 9
```
**Avantages** : Progression logique, évaluation complète
**Durée** : ~10-15 jours

### Option B : Prototype rapide (démo)
```
Phase 8 (interface) → Phase 5 (abstractif) → Phase 7 (Q&A) → Phase 6 & 9
```
**Avantages** : Démo fonctionnelle rapidement
**Durée** : ~12-18 jours

### Option C : Focus sur l'essentiel
```
Phase 5 (abstractif) → Phase 6 (évaluation) → Phase 8 (interface simple) → Phase 9
```
**Avantages** : Couvre l'essentiel du projet
**Durée** : ~8-12 jours
**Sacrifice** : Pas de Q&A (ou version simplifiée)

---

## 🔧 Améliorations Techniques Possibles

### Court terme (avant Phase 5) :
1. ✅ **Corriger `test_extractive_real_document.py`** (fait : utilise Plycopie.pdf)
2. 🔵 **Ajouter détection automatique du type de document**
   - Si début contient "Ministère/République/Université" → Document académique
   - Recommander TF-IDF/TextRank au lieu de Lead-3
3. 🔵 **Paramètre `num_sentences` dynamique**
   - Basé sur longueur du document
   - Exemple : 1 phrase tous les 100 mots
4. 🔵 **Filtrage des en-têtes administratifs**
   - Détecter et ignorer les N premières phrases si en-têtes

### Moyen terme (Phase 5-7) :
1. 🔵 **Cache pour modèles lourds** (BARThez, embeddings)
2. 🔵 **Logs structurés** (temps d'exécution, métriques)
3. 🔵 **API REST optionnelle** (Flask/FastAPI)
4. 🔵 **Support batch processing** (plusieurs PDFs)

### Long terme (Phase 8-9) :
1. 🔵 **Déploiement cloud** (Heroku/Railway/Hugging Face Spaces)
2. 🔵 **Base de données** (historique des résumés)
3. 🔵 **Multi-langue** (anglais, arabe)
4. 🔵 **OCR intégré** (Tesseract pour PDFs scannés)

---

## ⚠️ Problèmes à Résoudre

### 1. **Phase 3 non commitée** (URGENT)
**Statut** : ⚠️ Code local uniquement  
**Impact** : Risque de perte  
**Action** : Commiter avant de continuer

### 2. **Fichier PDF manquant**
**Problème** : Scripts référencent `Cours_IA_Colin_de_la_Higuera.pdf` (n'existe pas)  
**Solution** : ✅ Corrigé vers `Plycopie.pdf`

### 3. **Tests sur un seul PDF**
**Problème** : Validation limitée  
**Solution** : Ajouter 2-3 PDFs de test variés (court/long, académique/diaporama)

---

## 📊 Jalons Projet

### Jalon 3 : Données et protocole ✅ (Fait)
- Corpus XL-Sum
- Baseline Lead-3
- Fiche données

### Jalon 4 : Baselines extractives ✅ (Fait)
- TF-IDF, TextRank
- Comparaison ROUGE

### Jalon 5 : Évaluation résumés ⬜ (Phase 6)
- ROUGE complet
- Évaluation humaine
- Analyse erreurs

### Jalon 6 : Documentation ⬜ (Phase 9)
- README reproductible
- Rapport final

### Jalon 7 : Soutenance ⬜ (Phase 9)
- Diapositives
- Démo fonctionnelle

---

## 🎓 Conseil Pédagogique

### Approche recommandée :
1. **Semaine 1** : Phase 5 (Abstractif) + début Phase 6
2. **Semaine 2** : Fin Phase 6 + Phase 8 (Interface)
3. **Semaine 3** : Phase 7 (Q&A optionnel) ou Phase 9 (Finalisation)
4. **Semaine 4** : Phase 9 + répétition soutenance

### Points d'attention :
- ⏰ **BARThez sur CPU** : Peut être lent, prévoir Kaggle GPU
- 📊 **Évaluation humaine** : Prend du temps, ne pas sous-estimer
- 🎨 **Interface Streamlit** : Simple mais demande du design
- 📝 **Rapport final** : Commencer tôt, écrire au fur et à mesure

---

## 🚀 Action Immédiate Recommandée

### Choix 1 : Commiter Phase 3 et continuer vers Phase 5
```bash
# 1. Commiter Phase 3
git add src/preprocessing/ tests/test_*.py scripts/test_*.py docs/experiments.md docs/real_document_test_results.md
git commit -m "feat: Complete Phase 3 and test on real document"
git push

# 2. Créer branche pour Phase 5
git checkout -b feature/abstractive-summarization

# 3. Commencer BARThez
# Créer src/summarization/abstractive.py
```

### Choix 2 : Prototyper l'interface d'abord (démo rapide)
```bash
# 1. Commiter Phase 3
git add ... (même commande)
git commit -m "feat: Complete Phase 3 and test on real document"
git push

# 2. Créer branche interface
git checkout -b feature/streamlit-interface

# 3. Créer app/streamlit_app.py
# Interface simple avec les 3 méthodes extractives actuelles
```

---

## ❓ Questions à Répondre

Avant de continuer :

1. **Quelle option choisissez-vous ?**
   - A : Linéaire (Phase 5 → 6 → 7 → 8 → 9)
   - B : Prototype rapide (Phase 8 → 5 → 7 → 6 → 9)
   - C : Essentiel (Phase 5 → 6 → 8 → 9)

2. **Contraintes de temps ?**
   - Date de soutenance ?
   - Jalons intermédiaires obligatoires ?

3. **Ressources disponibles ?**
   - Accès à GPU (Kaggle/Colab) ?
   - Plusieurs PDFs de test ?

4. **Priorités pédagogiques ?**
   - Focus sur ML (abstractif) ?
   - Focus sur ingénierie (interface) ?
   - Focus sur évaluation (humaine) ?

---

## 📝 Notes

- **Phase 3 simplifiée** : ✅ Approuvée par ChatGPT (fusion de lignes retirée)
- **Test sur Plycopie.pdf** : ✅ Confirme TF-IDF > TextRank >> Lead-3
- **Prêt pour Phase 5** : ✅ Pipeline complet fonctionnel
- **26 tests** : ✅ Tous passent

**Le projet est en excellente santé !** 🎉

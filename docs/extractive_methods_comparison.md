# Comparaison des Méthodes Extractives - Phase 4

## Dataset d'évaluation
- **Corpus**: XL-Sum French
- **Split**: Test set
- **Nombre d'articles**: 1,086
- **Nombre de phrases par résumé**: 3

## Résultats ROUGE

| Méthode | ROUGE-1 | ROUGE-2 | ROUGE-L | Temps d'exécution |
|---------|---------|---------|---------|-------------------|
| **Lead-3** | **0.2370** | **0.0809** | **0.1626** | ~1 min 07s |
| **TF-IDF** | 0.1912 | 0.0558 | 0.1243 | ~1 min 13s |
| **TextRank** | 0.2089 | 0.0682 | 0.1445 | ~1 min 34s |

## Analyse comparative

### 1. Performance globale

**Classement par ROUGE-1** (le plus important) :
1. ✅ **Lead-3** : 0.2370 (baseline la plus forte)
2. 🥈 **TextRank** : 0.2089 (-11.86% vs Lead-3)
3. 🥉 **TF-IDF** : 0.1912 (-19.32% vs Lead-3)

**Classement par ROUGE-2** :
1. ✅ **Lead-3** : 0.0809
2. 🥈 **TextRank** : 0.0682 (-15.70% vs Lead-3)
3. 🥉 **TF-IDF** : 0.0558 (-31.02% vs Lead-3)

**Classement par ROUGE-L** :
1. ✅ **Lead-3** : 0.1626
2. 🥈 **TextRank** : 0.1445 (-11.13% vs Lead-3)
3. 🥉 **TF-IDF** : 0.1243 (-23.55% vs Lead-3)

### 2. Interprétation des résultats

#### Lead-3 (Baseline triviale)
**Forces** :
- ✅ Meilleurs scores sur toutes les métriques ROUGE
- ✅ Très rapide (~1 min pour 1,086 articles)
- ✅ Simple et déterministe
- ✅ Optimal pour les articles de presse (structure pyramidale inversée)

**Faiblesses** :
- ❌ Aucune analyse sémantique du contenu
- ❌ Suppose que l'information importante est toujours au début
- ❌ Ne fonctionne pas pour les documents longs ou académiques

**Pourquoi Lead-3 performe si bien ?**
- Les articles XL-Sum proviennent de **BBC News** (journalisme)
- Le style journalistique place les informations clés **au début** (lead)
- Les résumés de référence capturent souvent ce qui est dit en premier

#### TF-IDF (Approche statistique)
**Forces** :
- ✅ Identifie les termes importants par leur fréquence
- ✅ Indépendant de la position dans le document
- ✅ Rapide (~1 min 13s)

**Faiblesses** :
- ❌ Scores ROUGE significativement plus bas que Lead-3
- ❌ Ne capture pas les relations entre phrases
- ❌ Peut sélectionner des phrases redondantes
- ❌ Sensible aux mots rares mais peu informatifs

**Performance** :
- **ROUGE-1 : 0.1912** (-19.32% vs Lead-3)
- Perd presque 20% de couverture unigram
- Moins bon que simplement prendre le début

#### TextRank (Approche par graphe)
**Forces** :
- ✅ Utilise la structure du graphe de similarité
- ✅ Identifie les phrases centrales (hubs)
- ✅ Deuxième meilleur score global
- ✅ Plus robuste que TF-IDF

**Faiblesses** :
- ❌ Encore 11-16% en dessous de Lead-3
- ❌ Plus lent (~1 min 34s, +40% vs Lead-3)
- ❌ Complexité algorithmique plus élevée
- ❌ Dépend du seuil de similarité

**Performance** :
- **ROUGE-1 : 0.2089** (-11.86% vs Lead-3)
- Meilleur que TF-IDF mais pas meilleur que Lead-3
- Bon compromis entre simplicité et sophistication

### 3. Conclusion

#### Pour les articles de presse (XL-Sum) :
**Lead-3 est la meilleure méthode** pour ce corpus :
- Simple, rapide, et efficace
- Les journalistes suivent la structure "pyramide inversée"
- L'information clé est concentrée au début

#### Pour les documents académiques (objectif final) :
**TF-IDF et TextRank seront probablement meilleurs** :
- Les cours n'ont pas de structure "lead"
- L'information est distribuée tout au long du document
- TF-IDF/TextRank peuvent identifier les concepts clés n'importe où

#### Prochaines étapes :
1. ✅ Implémenter les 3 méthodes extractives (Phase 4 complète)
2. ⏳ Tester sur des PDF de cours réels (Phase 3 + évaluation qualitative)
3. ⏳ Implémenter l'approche abstractive (Phase 5)
4. ⏳ Comparer extractif vs abstractif (Phase 6)

## Recommandations

### Pour l'application SmartSum :
1. **Proposer les 3 méthodes** à l'utilisateur
2. **Lead-3** comme baseline rapide
3. **TextRank** comme méthode sophistiquée
4. **TF-IDF** comme alternative simple
5. Permettre à l'utilisateur de **choisir le nombre de phrases**

### Pour l'évaluation finale :
1. Tester sur des **cours réels en PDF**
2. Évaluation **humaine** de la qualité (fidélité, couverture, lisibilité)
3. Comparer avec le modèle **abstractif** (BARThez/mT5)
4. Analyser les **cas d'erreur** pour chaque méthode

## Date
Généré : 2026-12-19

## Notes techniques
- Toutes les évaluations sur CPU (pas de GPU requis pour extractif)
- spaCy fr_core_news_md pour segmentation
- sklearn pour TF-IDF et similarité cosinus
- NetworkX pour PageRank
- rouge_score pour métriques d'évaluation

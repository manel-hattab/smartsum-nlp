# Test des Méthodes Extractives sur Document Réel

**Date** : 2026-12-19  
**Document testé** : `data/Plycopie.pdf`  
**Type** : Polycopié universitaire (Méthodologie de recherche scientifique)

---

## 📊 Statistiques du Document

- **Nombre de caractères** : 170,547
- **Nombre de phrases** : 2,134
- **Type** : Document académique long (cours universitaire)
- **Structure** : Polycopié avec sections, définitions, exemples

---

## 🎯 Résultats des 3 Méthodes Extractives

### 1. **Lead-3** (3 premières phrases)

**Résumé généré** :
> République Algérienne Démocratique et Populaire
> Ministère de l'Enseignement Supérieur et de la Recherche Scientifique Faculté des lettres et des langues
> Département de français

**Statistiques** :
- Caractères : 176
- Mots : 23

**Analyse** :
- ❌ **Échec complet** : Capture uniquement l'en-tête administratif
- ❌ **Aucun contenu pertinent** : Pas d'information sur le cours
- ❌ **Confirme l'hypothèse** : Lead-3 ne fonctionne PAS pour les documents académiques

---

### 2. **TF-IDF** (Scoring par fréquence des termes)

**Résumé généré** :
> Nous pouvons trouver ce type de texte dans les mémoires de fin d'étude, les thèses, les
> articles scientifiques qui sont formulés par des chercheurs ou spécialistes à l'intention d'autres
> spécialistes. (Leclerc 1999)
>
> Il est important de souligner que les vérités énoncées et les idées développées dans le texte
> scientifique doivent s'appuyer « sur des connaissances probablement admises, sur des
> principes reconnus, sur des faits évidents, il faut dire sur quoi nous nous basons, manifester la
> valeur et la pertinence de cette source et montrer en quoi elle éclaire l'énoncé en question »
> Thibaudeau 1997, p 320.
>
> Ce qu'il faut savoir avant de rédiger une problématique [...]
>
> Un corpus est un ensemble de données (orales ou écrites) qui feront la base de toute
> recherche scientifique. [...]

**Statistiques** :
- Caractères : 2,186
- Mots : 351

**Analyse** :
- ✅ **Contenu pertinent** : Définitions du texte scientifique, corpus, problématique
- ✅ **Concepts clés capturés** : méthodologie de recherche, texte scientifique
- ✅ **Citations académiques** : Leclerc 1999, Thibaudeau 1997
- 🟡 **Longueur** : 12x plus long que Lead-3
- ✅ **Conclusion** : TF-IDF fonctionne BEAUCOUP mieux sur documents académiques

---

### 3. **TextRank** (Scoring par graphe de similarité)

**Résumé généré** :
> Dans le premier, l'objectif est de permettre à
> l'étudiant de connaitre les techniques de base de l'exploitation des éléments qui vont lui
> permettre de se rapprocher de la recherche scientifique dans les différents domaines.
>
> Cette séance va permettre aux étudiants de connaitre les
> techniques de la lecture et de la compréhension d'un ouvrage scientifique afin de les utiliser dans
> les futures recherches.
>
> Cette séance va permettre aux étudiants de connaitre les
> techniques de la recherche et de l'exploitation documentaire afin de réaliser un travail de
> recherche universitaire.

**Statistiques** :
- Caractères : 578
- Mots : 87

**Analyse** :
- ✅ **Contenu pédagogique** : Objectifs d'apprentissage bien capturés
- ✅ **Structure cohérente** : Phrases liées sémantiquement
- 🟡 **Redondance** : "Cette séance va permettre" répété 2 fois
- ✅ **Plus court** : 2.6x plus court que TF-IDF, 3.8x plus long que Lead-3
- ✅ **Conclusion** : TextRank identifie les phrases centrales (objectifs pédagogiques)

---

## 📈 Comparaison des Méthodes

| Méthode | Longueur (mots) | Pertinence | Couverture | Redondance | Note /10 |
|---------|-----------------|------------|------------|------------|----------|
| **Lead-3** | 23 | ❌ Très faible | ❌ 0% | ✅ Aucune | **1/10** |
| **TF-IDF** | 351 | ✅ Excellente | ✅ Large | ✅ Faible | **9/10** |
| **TextRank** | 87 | ✅ Bonne | 🟡 Moyenne | 🟡 Moyenne | **7/10** |

---

## 🎯 Conclusions Principales

### 1. **Lead-3 est INUTILE pour les documents académiques**
- Confirme l'hypothèse initiale
- Capture uniquement les en-têtes administratifs
- À éviter pour les polycopiés, thèses, articles scientifiques

### 2. **TF-IDF est le MEILLEUR pour ce type de document**
- Identifie les concepts clés (corpus, problématique, texte scientifique)
- Capture les définitions et citations académiques
- Résumé long mais très informatif

### 3. **TextRank est un BON compromis**
- Plus court que TF-IDF (87 vs 351 mots)
- Capture les objectifs pédagogiques
- Phrases sémantiquement connectées
- Légère redondance (répétition de structure)

---

## 💡 Recommandations

### Pour l'application SmartSum :

1. **Désactiver Lead-3 pour les documents longs** (>5 pages)
   - Ou afficher un avertissement : "Lead-3 non recommandé pour les documents académiques"

2. **Proposer TF-IDF par défaut** pour les polycopiés/thèses
   - Option "Résumé détaillé" (350+ mots)

3. **Proposer TextRank comme alternative**
   - Option "Résumé concis" (50-100 mots)

4. **Permettre à l'utilisateur de choisir la longueur**
   - Curseur : Court (3 phrases) → Moyen (5 phrases) → Long (10 phrases)

5. **Afficher les deux résumés côte à côte**
   - TF-IDF (détaillé) vs TextRank (concis)
   - Laisser l'utilisateur choisir

---

## 🔬 Différences avec XL-Sum (Articles de presse)

| Aspect | XL-Sum (News) | Polycopié (Académique) |
|--------|---------------|------------------------|
| **Structure** | Pyramide inversée | Hiérarchique (sections) |
| **Lead-3** | ✅ Fonctionne (23.7% ROUGE) | ❌ Échec (en-têtes) |
| **TF-IDF** | 🟡 Moyen (19.1% ROUGE) | ✅ Excellent |
| **TextRank** | 🟡 Bon (20.9% ROUGE) | ✅ Bon |
| **Meilleure méthode** | Lead-3 | TF-IDF |

---

## 🚀 Prochaines Étapes

### Tests supplémentaires recommandés :
1. ✅ Tester sur un autre PDF académique (si disponible)
2. 🔵 Implémenter sélection de longueur configurable
3. 🔵 Ajouter filtrage des en-têtes administratifs
4. 🔵 Détecter automatiquement le type de document (news vs académique)
5. 🔵 Implémenter résumé abstractif (BARThez) pour comparaison

### Améliorations possibles :
1. **Détection automatique** : Si début = "République/Ministère/Université" → Ignorer les N premières phrases
2. **Paramètre dynamique** : `num_sentences` basé sur longueur du document (3 phrases pour 10 pages = trop peu)
3. **Hybride** : Combiner TF-IDF + TextRank (moyenne des scores)

---

## 📊 Verdict Final

**Pour les documents académiques** :
- 🥇 **TF-IDF** : Meilleure méthode (concepts clés + définitions)
- 🥈 **TextRank** : Bon compromis (objectifs + cohérence)
- 🥉 **Lead-3** : À éviter (en-têtes inutiles)

**Le test confirme les hypothèses de la Phase 4** :
> "Pour les documents académiques (objectif final) :
> TF-IDF et TextRank seront probablement meilleurs"

✅ **Hypothèse validée !**

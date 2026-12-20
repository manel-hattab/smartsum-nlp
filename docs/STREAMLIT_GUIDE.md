# Guide d'Utilisation - Interface Web SmartSum

**Application:** Interface Streamlit pour SmartSum  
**Phase:** 7 (finale)  
**Statut:** ✅ Implémentée

---

## 🚀 Lancement de l'Application

### Windows

**Option 1 : Double-clic sur le fichier batch**
```
run_smartsum.bat
```

**Option 2 : Ligne de commande**
```bash
cd c:\Users\Pc\Documents\stuff\kraya\5eme\NLP\SmartSum
.venv\Scripts\activate
streamlit run app/smartsum_app.py
```

### Linux/Mac

```bash
cd /path/to/SmartSum
source .venv/bin/activate
streamlit run app/smartsum_app.py
```

**L'application s'ouvrira automatiquement dans votre navigateur à l'adresse :**
```
http://localhost:8501
```

---

## 📋 Utilisation de l'Interface

### 1. Upload de Document

**Étape 1 :** Dans la barre latérale gauche, cliquez sur "Browse files"

**Étape 2 :** Sélectionnez votre document (PDF ou TXT)

**Étape 3 :** Le document est automatiquement chargé et prétraité

**Informations affichées :**
- Nombre de phrases
- Nombre de caractères
- Nombre de mots

---

### 2. Résumé Automatique (Onglet 1)

#### Générer un Résumé

**Étape 1 :** Choisir la méthode de résumé
- **Lead-3 :** Premières phrases du document
- **TF-IDF :** Sélection par importance des termes
- **TextRank :** Algorithme basé sur graphe
- **mT5 (Abstractif) :** Reformulation avec modèle neuronal

**Étape 2 :** Pour les méthodes extractives, ajuster le nombre de phrases (1-10)

**Étape 3 :** Cliquer sur "🚀 Générer le résumé"

#### Résultat Affiché

- ✅ Résumé généré
- ⏱️ Temps de génération
- 📊 Statistiques :
  - Nombre de mots du résumé
  - Nombre de mots de l'original
  - Taux de compression

#### Temps de Génération Typiques

| Méthode | Temps (Plycopie.pdf) |
|---------|----------------------|
| Lead-3 | < 0.1s |
| TF-IDF | < 0.5s |
| TextRank | < 1s |
| mT5 (Abstractif) | 10-60s (selon longueur) |

---

### 3. Question Answering (Onglet 2)

#### Poser une Question

**Étape 1 :** Attendre l'indexation du document (automatique, ~2s)

**Étape 2 :** Entrer votre question dans le champ texte

**Exemples de bonnes questions :**
- "Quel est le niveau concerné ?"
- "Quel est le volume horaire ?"
- "Quelles sont les modalités d'évaluation ?"
- "Qui est l'auteur du document ?"

**Étape 3 :** Cliquer sur "🔍 Rechercher"

#### Résultat avec Réponse Trouvée

**Affichage :**
- ✅ **Réponse :** Texte extrait du document
- **Confiance :** Score de 0% à 100%
- 📚 **Passages sources :**
  - Texte complet du passage
  - Score de pertinence
  - Position dans le document

**Interprétation de la confiance :**
- **80-100% :** Très fiable ✅
- **50-80% :** Fiable ✅
- **20-50% :** Incertain ⚠️
- **0-20% :** Peu fiable ❌

#### Résultat sans Réponse

**Affichage :**
- ⚠️ **Pas de réponse trouvée**
- **Raison :**
  - "Aucun passage pertinent trouvé" → Sujet absent du document
  - "Pas de réponse trouvée" → Sujet présent mais réponse non extractible
  - "Confiance insuffisante" → Réponse potentielle mais score faible

**Conseils :**
- Reformulez la question différemment
- Utilisez des mots-clés du document
- Préférez les questions factuelles directes

---

### 4. Comparaison des Méthodes (Onglet 3)

#### Comparer Toutes les Méthodes

**Étape 1 :** Choisir le nombre de phrases pour les extractifs (1-5)

**Étape 2 :** Cliquer sur "🔄 Comparer toutes les méthodes"

**Étape 3 :** Attendre la génération (peut prendre 1-2 minutes pour mT5)

#### Résultat de la Comparaison

**Affichage côte à côte :**
- **Colonne gauche :**
  - Lead-3
  - TF-IDF
- **Colonne droite :**
  - TextRank
  - mT5

**Pour chaque méthode :**
- Résumé généré
- Temps de génération
- Nombre de mots

**Tableau comparatif :**
- Vue d'ensemble des statistiques
- Type (Extractif/Abstractif)

**Utilité :**
- Choisir la meilleure méthode selon vos besoins
- Comparer vitesse vs qualité
- Évaluer la concision

---

## ⚙️ Fonctionnalités Avancées

### Cache des Modèles

**Avantage :** Les modèles lourds (mT5, CamemBERT) sont chargés une seule fois

**Comportement :**
- Premier résumé mT5 : ~10s de chargement + génération
- Résumés suivants : Génération uniquement (rapide)
- Première question : ~5s de chargement + réponse
- Questions suivantes : Réponse uniquement (1-2s)

### Changement de Document

**Pour charger un nouveau document :**
1. Cliquer sur "🔄 Nouveau document" dans la barre latérale
2. L'ancien document est déchargé
3. Uploader le nouveau document

**Comportement :**
- Les modèles restent en mémoire (pas de rechargement)
- Seul le document change
- Le document est réindexé pour le QA

---

## 🎨 Interface

### Structure

```
┌─────────────────────────────────────────────────┐
│ 📄 SmartSum                                     │
│ Résumé automatique et Question Answering        │
├─────────────────────────────────────────────────┤
│                                                  │
│ [Sidebar]              [Contenu Principal]       │
│                                                  │
│ 📁 Document            📊 Informations          │
│ [Upload]                                        │
│                       ┌──────────────────────┐  │
│ ✓ Plycopie.pdf        │ Tab 1: Résumé        │  │
│                       │ Tab 2: QA            │  │
│ 🔄 Nouveau doc        │ Tab 3: Comparaison   │  │
│                       └──────────────────────┘  │
│ ℹ️ À propos                                     │
│                                                  │
└─────────────────────────────────────────────────┘
```

### Codes Couleurs

- **Bleu :** Informations et en-têtes
- **Vert :** Succès et réponses trouvées
- **Jaune :** Avertissements et pas de réponse
- **Gris :** Contenu neutre et résumés

---

## 🐛 Résolution de Problèmes

### Problème : Application ne démarre pas

**Solutions :**
1. Vérifier que l'environnement virtuel est activé
2. Vérifier que Streamlit est installé :
   ```bash
   pip install streamlit
   ```
3. Vérifier la version Python :
   ```bash
   python --version  # Doit être 3.11.x
   ```

### Problème : Erreur lors de l'upload

**Solutions :**
1. Vérifier le format du fichier (PDF ou TXT)
2. Vérifier que le fichier n'est pas corrompu
3. Essayer avec un fichier plus petit
4. Vérifier l'espace disque disponible

### Problème : mT5 très lent

**Comportement normal :**
- Premier chargement : ~10s
- Documents longs (>1000 phrases) : Peut prendre plusieurs minutes

**Solutions :**
- Utiliser les méthodes extractives (Lead-3, TF-IDF, TextRank) pour vitesse
- Attendre patiemment pour mT5
- Le résultat est mis en cache

### Problème : RAG ne trouve jamais de réponses

**Solutions :**
1. Vérifier que le document contient bien l'information
2. Reformuler la question avec des mots-clés du document
3. Essayer des questions plus directes et factuelles
4. Consulter les passages récupérés (même sans réponse)

### Problème : Application se ferme

**Solution :**
- Relancer avec `run_smartsum.bat`
- Vérifier les logs dans le terminal

---

## 📊 Performances

### Capacité

**Documents supportés :**
- **PDF :** Jusqu'à 100+ pages
- **TXT :** Plusieurs Mo
- **Phrases :** Testé jusqu'à 2000+ phrases

**Limitations :**
- mT5 lent sur documents très longs (>2000 phrases)
- Mémoire RAM : ~2-3 GB nécessaires avec modèles chargés

### Temps de Réponse

**Résumés extractifs :** < 1s  
**Résumé mT5 (court) :** 10-20s  
**Résumé mT5 (long) :** 1-5 minutes  
**Question QA :** 1-3s  

---

## ✅ Checklist d'Utilisation

### Pour un Résumé Rapide

- [ ] Upload document
- [ ] Choisir Lead-3 ou TextRank
- [ ] Ajuster nombre de phrases
- [ ] Générer

**Temps total :** ~10 secondes

### Pour une Analyse Complète

- [ ] Upload document
- [ ] Générer résumé avec chaque méthode
- [ ] Comparer les résultats
- [ ] Poser 3-5 questions via QA
- [ ] Consulter les passages sources

**Temps total :** ~5-10 minutes

---

## 🎓 Conseils d'Utilisation

### Pour Documents Académiques (Plycopie, etc.)

**Résumé :**
- ✅ **Recommandé :** TextRank (bon compromis vitesse/qualité)
- ⚠️ **Éviter :** mT5 (hallucinations observées, voir Phase 5)

**QA :**
- ✅ Questions factuelles sur objectifs, prérequis, évaluation
- ✅ Questions sur structure et contenu
- ❌ Questions d'opinion ou abstraites

### Pour Articles de Presse

**Résumé :**
- ✅ **Recommandé :** mT5 (reformulation naturelle)
- ✅ **Alternative :** TextRank

**QA :**
- ✅ Questions 5W1H (Qui, Quoi, Quand, Où, Pourquoi, Comment)
- ✅ Faits et événements

### Pour Documents Longs

**Résumé :**
- ✅ Lead-3 pour aperçu très rapide
- ✅ TextRank pour résumé de qualité
- ⚠️ mT5 possible mais lent

**QA :**
- ✅ Idéal pour trouver information spécifique
- ✅ Plus rapide que lire tout le document

---

## 🔐 Données et Confidentialité

**Traitement local :**
- ✅ Tous les documents restent sur votre ordinateur
- ✅ Aucune donnée envoyée en ligne
- ✅ Modèles exécutés localement

**Fichiers temporaires :**
- Les documents uploadés sont sauvegardés temporairement
- Supprimés à la fermeture de l'application
- Ou lors du changement de document

---

## 📞 Support

**Documentation complète :**
- Architecture RAG : `docs/rag_architecture.md`
- Guide RAG : `docs/rag_usage_guide.md`
- Résumé Phase 6 : `docs/PHASE6_SUMMARY.md`

**Tests du système :**
- Tests unitaires : `pytest tests/`
- Demo RAG : `python scripts/demo_rag.py`

---

## 🎯 Cas d'Usage Typiques

### 1. Résumer un Polycopié Rapidement

```
1. Upload Plycopie.pdf
2. Onglet "Résumé"
3. Choisir TextRank, 5 phrases
4. Générer
```

### 2. Trouver une Information Précise

```
1. Upload document
2. Onglet "Question Answering"
3. Poser: "Quel est le volume horaire ?"
4. Consulter passages sources
```

### 3. Comparer Toutes les Approches

```
1. Upload document
2. Onglet "Comparaison"
3. Choisir 3 phrases
4. Comparer
5. Analyser tableau statistiques
```

### 4. Exploration Interactive

```
1. Upload document
2. Générer résumé TextRank (aperçu)
3. Lire le résumé
4. Poser questions sur points intéressants
5. Approfondir avec passages sources
```

---

**Version :** 1.0  
**Date :** 2026-12-20  
**Projet :** SmartSum - Phase 7 (Interface Web)

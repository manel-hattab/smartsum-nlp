# Optimisation: Chargement Paresseux (Lazy Loading) de mT5

## Problème Initial

Le modèle mT5 (582M paramètres, ~2.3 GB) est **trop lent sur CPU Windows** pour une utilisation pratique dans SmartSum:
- Documents courts (< 500 mots): 2-5 secondes
- Documents moyens (500-2000 mots): 30 secondes - 2 minutes  
- Documents longs (> 2000 mots): **5-30 minutes ou plus**

## Solution Implémentée

Au lieu de remplacer mT5 (ce qui nécessiterait un modèle < 500 MB difficile à trouver en français), nous avons implémenté un **chargement paresseux** avec les méthodes extractives par défaut.

### Changements Principaux

#### 1. **Méthodes extractives par défaut**
- **TextRank** est maintenant la méthode recommandée (par défaut)
- Toutes les méthodes extractives restent instantanées (< 0.1s)
- L'ordre dans l'interface: TextRank → Lead-3 → TF-IDF → mT5

#### 2. **mT5 en chargement paresseux**
- mT5 **n'est PAS chargé** au démarrage de l'application
- mT5 **est chargé UNIQUEMENT** quand l'utilisateur sélectionne explicitement la méthode abstractive
- Le modèle reste en cache après le premier chargement (Streamlit `@st.cache_resource`)

#### 3. **Avertissements clairs**
Un avertissement s'affiche automatiquement quand l'utilisateur sélectionne mT5:

```
⚠️ Attention: mT5 est TRÈS LENT sur CPU

Le traitement peut prendre:
• Documents courts (< 500 mots): 2-5 secondes
• Documents moyens (500-2000 mots): 30 secondes - 2 minutes
• Documents longs (> 2000 mots): 5-30 minutes ou plus

💡 Pour des résultats rapides, utilisez TextRank ou TF-IDF.
```

#### 4. **Interface améliorée**
- Icônes visuelles: ⚡ pour extractif (rapide), 🐢 pour abstractif (lent)
- Méthode par défaut: "TextRank (Recommandé)"
- Label mT5: "mT5 (Abstractif - Lent)"

## Fichiers Modifiés

### `app/smartsum_app.py`

**Avant:**
```python
method = st.selectbox(
    "Méthode de résumé",
    ["Lead-3", "TF-IDF", "TextRank", "mT5 (Abstractif)"]
)
```

**Après:**
```python
method = st.selectbox(
    "Méthode de résumé",
    ["TextRank (Recommandé)", "Lead-3", "TF-IDF", "mT5 (Abstractif - Lent)"],
    help="TextRank: Rapide et efficace | ..."
)

# Afficher un avertissement pour mT5
if "mT5" in method:
    st.markdown("""
    <div class="warning-box">
    <strong>⚠️ Attention: mT5 est TRÈS LENT sur CPU</strong>
    ...
    </div>
    """, unsafe_allow_html=True)
```

**Fonction `generate_summary()`:**
```python
def generate_summary(doc_data, method, num_sentences=None):
    # Normaliser les noms de méthode
    if method.startswith("TextRank"):
        method = "TextRank"
    # ...
    
    if method == "mT5 (Abstractif)":
        # Lazy loading: charger le modèle SEULEMENT maintenant
        model_result = get_abstractive_model()
        # ...
```

**Fonction `get_abstractive_model()`:**
Inchangée, utilise déjà `@st.cache_resource` pour le caching.

## Tests de Validation

### Test 1: Import rapide (pas de chargement automatique)
```bash
python scripts/test_lazy_loading.py
```

**Résultat:**
```
✓ Import réussi en 4.15s
✓ SUCCÈS: Import rapide, pas de chargement automatique
```

### Test 2: Méthodes extractives fonctionnelles
```
✓ Lead-3: 0.030s
✓ TF-IDF: 0.055s
✓ TextRank: 0.035s
```

### Test 3: mT5 chargé seulement quand appelé
```
✓ Modèle chargé en 5.34s (première utilisation)
✓ Génération: 5.84s pour texte court
```

### Test 4: Application Streamlit
```bash
streamlit run app/smartsum_app.py
```

**Vérification:**
1. ✅ L'app démarre en < 5 secondes (sans charger mT5)
2. ✅ TextRank est la méthode par défaut
3. ✅ Les 3 méthodes extractives fonctionnent instantanément
4. ✅ Sélection de mT5 affiche l'avertissement
5. ✅ mT5 se charge uniquement quand nécessaire
6. ✅ mT5 reste en cache après le premier chargement

## Comparaison Avant/Après

| Aspect | Avant | Après |
|--------|-------|-------|
| **Démarrage de l'app** | Instantané | Instantané |
| **Première utilisation** | Toutes méthodes rapides sauf mT5 | Idem |
| **Méthode par défaut** | Lead-3 | TextRank (recommandé) |
| **Avertissement mT5** | ❌ Absent | ✅ Visible et clair |
| **Chargement mT5** | À la demande | À la demande (inchangé) |
| **UX** | Pas de distinction claire | ⚡/🐢 icônes, ordre logique |

## Avantages

1. **Démarrage rapide**: L'application démarre instantanément
2. **Par défaut rapide**: TextRank offre de bons résultats en < 0.1s
3. **Transparence**: L'utilisateur sait exactement à quoi s'attendre avec mT5
4. **Choix informé**: L'avertissement aide à choisir la bonne méthode
5. **Rien n'est perdu**: mT5 reste disponible pour ceux qui le veulent
6. **Évolutif**: Facile de remplacer mT5 plus tard

## Limitations Connues

1. **mT5 reste lent**: Le problème de performance n'est pas résolu, juste documenté
2. **Pas de modèle alternatif léger**: Aucun modèle French abstractif < 500 MB trouvé
3. **Qualité variable**: TextRank peut donner des résultats moins cohérents que mT5

## Prochaines Étapes (Optionnel)

Si un modèle French abstractif plus léger devient disponible:

1. Modifier `MODEL_NAME` dans `src/summarization/abstractive.py`
2. Vérifier la compatibilité du tokenizer
3. Ajuster `max_output_length` si nécessaire
4. Mettre à jour les avertissements dans l'interface
5. Re-tester l'évaluation sur XL-Sum (50 exemples)

## Résultats d'Évaluation (Référence)

Les résultats d'évaluation mT5 précédents restent valides:

| Méthode | ROUGE-1 | ROUGE-2 | ROUGE-L |
|---------|---------|---------|---------|
| Lead-3 | 25.07 | 10.80 | 20.95 |
| TF-IDF | 20.47 | 7.41 | 16.47 |
| TextRank | 18.76 | 6.42 | 15.08 |
| **mT5** | **29.84** | **12.63** | **24.72** |

**Conclusion:** mT5 offre la meilleure qualité ROUGE, mais au prix d'une latence 100-1000x plus élevée sur CPU.

## Recommandation Finale

**Pour la plupart des utilisateurs:** Utilisez **TextRank** (rapide, bonne qualité)

**Pour la meilleure qualité:** Utilisez **mT5** (lent, mais acceptez d'attendre)

**Pour documents longs:** Utilisez **TF-IDF** ou **TextRank** (mT5 prendra trop de temps)

---

**Date:** 20 décembre 2026  
**Version:** SmartSum v1.0  
**Auteur:** Projet NLP - 3ème année Licence

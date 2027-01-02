# SmartSum

SmartSum est une application web qui aide à lire un document français. On importe un fichier PDF ou TXT, puis on peut :

- **le résumer** avec une méthode extractive ou abstractive, en version courte, moyenne ou longue ;
- **comparer** les 4 méthodes de résumé côte à côte ;
- **noter** chaque résumé de 1 à 5 ;
- **poser des questions** dans un chat. La réponse vient toujours du document, et l'application le dit quand elle ne trouve pas l'information.

Projet de semestre NLP, 5ème année, 2026-2027.

## Installation

Il faut Python 3.11 et une connexion internet.

```
git clone https://github.com/manel-hattab/smartsum-nlp.git
cd smartsum-nlp
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Sous Linux ou Mac, la quatrième ligne devient `source .venv/bin/activate`.

## Lancer l'application

```
streamlit run app/smartsum_app.py
```

Sous Windows, on peut aussi double-cliquer sur `run_smartsum.bat`.

L'application s'ouvre sur http://localhost:8501. Le bouton **Essayer avec l'exemple** charge un petit cours sur les abeilles. Le premier résumé BARThez et la première question sont plus lents, car les modèles sont téléchargés à ce moment-là.

## Comment ça marche

1. **Lecture** (`src/preprocessing.py`) : extraire le texte, enlever les en-têtes et les pieds de page, découper en phrases avec spaCy.
2. **Résumé extractif** (`src/extractive.py`) : garder des phrases du document.
   - *Lead* prend les premières phrases. C'est la baseline, le point de comparaison le plus simple.
   - *TF-IDF* prend les phrases qui contiennent les mots importants.
   - *TextRank* prend les phrases qui ressemblent le plus aux autres.
3. **Résumé abstractif** (`src/abstractive.py`) : le modèle [BARThez](https://huggingface.co/moussaKam/barthez-orangesum-abstract) reformule le texte avec ses propres phrases. Un document long est résumé partie par partie.
4. **Questions** (`src/qa.py`) :
   - TF-IDF cherche les 3 passages les plus proches de la question ;
   - [CamemBERT](https://huggingface.co/etalab-ia/camembert-base-squadFR-fquad-piaf) extrait la réponse de ces passages ;
   - si les passages parlent d'autre chose ou si la confiance est inférieure à 30 %, l'application répond que l'information est absente.
5. **Avis** (`src/ratings.py`) : enregistrer les notes des utilisateurs et calculer les moyennes.

Les deux modèles sont utilisés tels quels, sans entraînement supplémentaire.

## Organisation du projet

```
app/smartsum_app.py     interface Streamlit
src/                    code : lecture, résumés, questions, avis, évaluation
scripts/                les deux scripts d'évaluation
data/corpus/            document d'exemple, résumés de référence, questions
results/                résultats des évaluations et avis des utilisateurs
tests/                  tests automatiques
```

## Données

**Cours sur les abeilles** (`data/corpus/`) : 8 pages, 1 603 mots, 8 chapitres. Le texte, les 8 résumés de référence et les 50 questions ont été créés pour ce projet. C'est un corpus volontairement simple.

**XL-Sum, partie française** : articles de BBC Afrique avec leur résumé. Le jeu de données est téléchargé automatiquement depuis [Hugging Face](https://huggingface.co/datasets/csebuetnlp/xlsum). Licence CC BY-NC-SA 4.0 : usage non commercial, en citant la source (Hasan et al., 2021). Le fichier `results/resumes_xlsum.json` contient des extraits de ces articles, sous la même licence.

## Résultats

### Résumés

ROUGE compare les mots du résumé produit à ceux du résumé de référence : 0 = rien en commun, 1 = identique.

| Méthode | Abeilles (8 chapitres) R-1 / R-2 / R-L | XL-Sum (100 articles) R-1 / R-2 / R-L |
|---|---|---|
| Lead (baseline) | **0.379 / 0.215 / 0.331** | 0.249 / **0.095** / 0.185 |
| TF-IDF | 0.310 / 0.092 / 0.215 | 0.215 / 0.055 / 0.136 |
| TextRank | 0.375 / 0.184 / 0.272 | 0.228 / 0.069 / 0.165 |
| BARThez | 0.267 / 0.102 / 0.216 | **0.267** / 0.093 / **0.205** |

- Sur les articles de presse, BARThez a le meilleur ROUGE-1, mais son avance sur Lead est trop petite pour être sûre : +0.018, intervalle de confiance à 95 % de -0.010 à +0.046.
- TF-IDF est nettement moins bon que Lead sur la presse.
- Sur les abeilles, Lead et TextRank sont presque à égalité. Avec 8 chapitres seulement, aucun écart de ROUGE-1 avec Lead n'est sûr.
- Lead est difficile à battre, car un article ou un chapitre commence souvent par l'essentiel.

Les longueurs (2 phrases pour les méthodes extractives, un seul petit résumé pour BARThez) ont été choisies sur la partie validation de XL-Sum, pas sur les données du tableau.

**Un bon score ne garantit pas un résumé vrai.** Imposer une longueur minimale à BARThez donnait un ROUGE-1 un peu meilleur en validation (0.287 au lieu de 0.275, sur 48 articles). Mais en lisant les résumés du cours, on voyait plus d'erreurs. Par exemple, BARThez écrivait que le miel « doit être donné aux bébés de moins d'un an », alors que le cours dit le contraire. Ce réglage a donc été retiré.

### Questions sur le cours des abeilles

| Questions | Réponse présente dans le document | Réponse absente du document |
|---|---|---|
| Réglage (20) | 13 / 14 bonnes réponses | 6 / 6 absences détectées |
| **Test (30)** | **18 / 20 bonnes réponses** | **9 / 10 absences détectées** |

Les seuils ont été réglés seulement sur les questions de réglage. Le premier passage du test donnait 17 / 20. Deux bugs ont ensuite été corrigés, sans changer les seuils : la lecture du PDF coupait une phrase en deux (le score est passé à 18 / 20), et le contrôle d'absence ne reconnaissait pas certains mots, comme « carbone » (aucun effet sur ce test).

### Refaire les mesures

```
python scripts/evaluate_qa.py reglage
python scripts/evaluate_qa.py
python scripts/evaluate_summaries.py
python scripts/evaluate_summaries.py xlsum
```

La dernière commande prend 10 à 15 minutes sans carte graphique. Pour un essai rapide : `python scripts/evaluate_summaries.py xlsum 20`.

### Avis des utilisateurs

ROUGE ne dit pas si un résumé est vrai. Dans l'application, l'utilisateur peut donc noter chaque résumé de 1 à 5 :

- **fidélité** : est-ce que tout est vrai ?
- **couverture** : les idées importantes sont-elles là ?
- **lisibilité** : est-ce clair et bien écrit ?

Les avis sont enregistrés dans `results/avis_utilisateurs.csv` (date, nom du document, méthode, longueur et notes, sans le texte). La page **Comparer** affiche la moyenne de chaque méthode. **Pour l'instant, il y a trop peu d'avis pour tirer une conclusion.**

## Limites

- **BARThez peut se tromper.** Dans le résumé long du cours, il écrit qu'une ouvrière née en été « peut vivre plusieurs mois ». Le cours dit six semaines : ce sont les ouvrières nées en automne qui vivent plusieurs mois. L'application affiche un avertissement.
- **BARThez oublie des idées.** Sur le chapitre 4, il ne parle que des faux bourdons, pas des métiers des ouvrières.
- **Le chat peut se tromper.** À la question « Combien d'abeilles y a-t-il dans une colonie en hiver ? », il répond « quinze kilos », qui est une quantité de miel.
- **Le chat ne répond pas par oui ou non.** Il montre le passage le plus proche.
- **Chaque question est indépendante.** Le chat ne comprend pas « et elle ? » après une première question.
- **Les documents longs et complexes restent difficiles.** Les scores ci-dessus valent pour un cours simple, pas pour tous les documents.
- **Les PDF scannés ne sont pas lus**, car ce sont des images.

## Tests

```
python -m pytest
```

Les tests utilisent de faux modèles pour rester rapides et fonctionner sans téléchargement.

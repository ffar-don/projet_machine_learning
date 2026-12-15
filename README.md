Projet ML : risque de décès par paludisme chez l'enfant de moins de 5 ans
M2 Informatique - UNZ

Option retenue : **A** (enfants < 5 ans, modèle prédictif) avec **B** (femmes enceintes, analyse descriptive) en complément.

## Contenu
| Fichier | Rôle |
|---|---|
| `projet_ml_paludisme.ipynb` | Notebook commenté et exécuté : données, exploration, comparaison des algorithmes, évaluation, interprétation |
| `app.py` | IHM Streamlit (prédiction, exploration, femmes enceintes, méthode) |
| `donnees_sources.py` | Tableaux publiés dans les thèses, recopiés avec leur référence (Tableau III à VI, etc.) |
| `construire_dataset.py` | Reconstitue le dataset de 480 enfants et vérifie chaque effectif publié |
| `modele.py` | Fonctions communes (encodage, pipeline, odds ratios) |
| `entrainer_modele.py` | Entraîne le modèle final et enregistre `models/` |
| `data/` | `dataset_enfants_reconstruit.csv`, `tableaux_sources_enfants.csv`, `tableaux_sources_gestantes.csv`, `dictionnaire_variables.csv` |
| `excel/` | **Pour Excel** : `donnees_projet_paludisme.xlsx` (5 feuilles) et CSV au séparateur « ; » (`exporter_excel.py` les régénère) |
| `models/` | Modèle entraîné (`.joblib`) et métriques (`.json`) |

## Installation et lancement
```bash
pip install -r requirements.txt
python construire_dataset.py      # (re)génère les CSV
python entrainer_modele.py        # (ré)entraîne le modèle
python exporter_excel.py          # (ré)génère les fichiers Excel
streamlit run app.py              # lance l'IHM dans le navigateur
jupyter notebook projet_ml_paludisme.ipynb
```

## Résultats (jeu de test 20 %, seuil 0,24)
Exactitude 88,5 % · Précision 80,4 % · Rappel 94,9 % · F1 87,1 % · AUC 0,95.
Validation croisée 5 plis x 3 : régression logistique AUC 0,973 (meilleur), forêt aléatoire 0,963, SVM linéaire 0,961,
KNN 0,950, MLP 0,946, arbre de décision 0,871.

## Sources
- Yanogo T. G., *Facteurs associés à la létalité du paludisme chez les enfants de moins de cinq ans au CHUP-CDG, 2018-2022*, BFELTP, 2023.
- Youl S. E., *Paludisme et grossesse : étude clinique, thérapeutique et pronostique au CHU-YO*, thèse de médecine n° 410, 2021.
- Kéré M. N. O. F., *Étude des facteurs associés au paludisme chez l'adulte en zone urbaine, région du Centre*, thèse n° 702, 2023 (lue, non modélisée).
- Yaméogo J.-B., *Connaissances, attitudes et pratiques d'utilisation des insecticides de santé publique dans les ménages à Ouagadougou*, mémoire de master, 2023 (lu, non utilisé).

## Ouvrir les données dans Excel
Excel en français attend le séparateur « ; » : les CSV du dossier `data/` (séparés par des virgules, utilisés par le code Python) s'affichent donc dans une seule colonne. Utilisez `excel/donnees_projet_paludisme.xlsx` ou les CSV `*_excel.csv`.

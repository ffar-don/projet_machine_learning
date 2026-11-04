"""
Entraîne le modèle final (régression logistique) et enregistre :
  - models/modele_logreg.joblib : pipeline complet (encodage + modèle)
  - models/metriques.json       : métriques de validation croisée, seuil de décision, etc.

Usage :  python entrainer_modele.py
"""
import json
import warnings

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, fbeta_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split

from modele import (CHEMIN_METRIQUES, CHEMIN_MODELE, CIBLE, VARS_CAT, VARS_NUM,
                    charger_donnees, pipeline, predictions_oof)

warnings.filterwarnings("ignore")


def choisir_seuil(y, probas, beta=2.0):
    """Seuil maximisant le score F-beta (beta=2 : le rappel compte 2x plus que la précision)."""
    seuils = np.arange(0.10, 0.91, 0.01)
    scores = [fbeta_score(y, probas >= s, beta=beta) for s in seuils]
    return float(round(seuils[int(np.argmax(scores))], 2))


def main():
    df = charger_donnees()
    X, y = df[VARS_NUM + VARS_CAT], df[CIBLE]

    # 1) Choix de l'hyperparamètre C (force de régularisation) par validation croisée
    grille = GridSearchCV(pipeline(LogisticRegression(max_iter=3000), df),
                          {"modele__C": [0.01, 0.1, 0.3, 1, 3, 10]},
                          cv=StratifiedKFold(5, shuffle=True, random_state=42),
                          scoring="roc_auc").fit(X, y)
    C = float(grille.best_params_["modele__C"])
    lr = LogisticRegression(C=C, max_iter=3000)

    # 2) Seuil de décision choisi sur des probabilités hors échantillon
    probas_oof = predictions_oof(lr, df)
    seuil = choisir_seuil(y, probas_oof)

    # 3) Évaluation sur un jeu de test mis de côté (20 %)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    m_eval = pipeline(LogisticRegression(C=C, max_iter=3000), df).fit(Xtr, ytr)
    p = m_eval.predict_proba(Xte)[:, 1]
    tn, fp, fn, tp = confusion_matrix(yte, p >= seuil).ravel()
    metriques = {
        "C": C, "seuil": seuil, "n": int(len(df)), "n_deces": int(y.sum()),
        "cv_auc_oof": float(roc_auc_score(y, probas_oof)),
        "test": {"accuracy": accuracy_score(yte, p >= seuil), "precision": precision_score(yte, p >= seuil),
                 "recall": recall_score(yte, p >= seuil), "f1": f1_score(yte, p >= seuil),
                 "auc": roc_auc_score(yte, p), "VP": int(tp), "FP": int(fp), "FN": int(fn), "VN": int(tn)},
    }

    # 4) Modèle final entraîné sur toutes les données
    final = pipeline(LogisticRegression(C=C, max_iter=3000), df).fit(X, y)
    CHEMIN_MODELE.parent.mkdir(exist_ok=True)      # crée models/ si besoin
    joblib.dump(final, CHEMIN_MODELE)
    CHEMIN_METRIQUES.write_text(json.dumps(metriques, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metriques, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""
Fonctions communes (notebook, entraînement, application Streamlit).

Variables explicatives : celles connues À L'ADMISSION (contexte social, clinique,
biologie). Les variables de traitement (indication de transfusion, transfusion) sont
exclues : elles sont postérieures à l'admission et dépendent de la gravité.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from donnees_sources import REFERENCES, SOURCES_ENFANTS

RACINE = Path(__file__).parent
CHEMIN_DATASET = RACINE / "data" / "dataset_enfants_reconstruit.csv"
CHEMIN_MODELE = RACINE / "models" / "modele_logreg.joblib"
CHEMIN_METRIQUES = RACINE / "models" / "metriques.json"

CIBLE = "deces"
VARS_NUM = ["age_mois"]
VARS_CAT = [v for v, i in SOURCES_ENFANTS.items() if i["role"] == "explicative"]
VARS_EXCLUES = [v for v, i in SOURCES_ENFANTS.items() if i["role"] == "exclue"]
LIBELLES = {v: i["libelle"] for v, i in SOURCES_ENFANTS.items()}
LIBELLES["age_mois"] = "Âge (mois)"


def charger_donnees():
    """Charge le dataset et regroupe 'Riche' (3 enfants seulement) avec 'Moyen'."""
    df = pd.read_csv(CHEMIN_DATASET, encoding="utf-8-sig")
    df["richesse"] = df["richesse"].replace({"Moyen": "Moyen ou riche", "Riche": "Moyen ou riche"})
    return df


def modalites(df, var):
    """Modalités d'une variable, la référence (moins risquée) en premier."""
    ref = REFERENCES[var]
    autres = sorted(m for m in df[var].unique() if m != ref)
    return [ref] + autres


def preprocesseur(df, avec_reference=True):
    """Standardise l'âge et encode les catégories (référence supprimée -> odds ratios lisibles)."""
    drop = [REFERENCES[v] for v in VARS_CAT] if avec_reference else None
    return ColumnTransformer([
        ("num", StandardScaler(), VARS_NUM),
        ("cat", OneHotEncoder(drop=drop, sparse_output=False), VARS_CAT),
    ])


def pipeline(estimateur, df):
    return Pipeline([("prep", preprocesseur(df, avec_reference=True)), ("modele", estimateur)])


def predictions_oof(estimateur, df, repetitions=3, graine=42):
    """Probabilités « hors échantillon » (validation croisée 5 plis répétée)."""
    X, y = df[VARS_NUM + VARS_CAT], df[CIBLE]
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=repetitions, random_state=graine)
    probas = np.zeros(len(df)); comptes = np.zeros(len(df))
    for train, test in cv.split(X, y):
        m = pipeline(estimateur, df).fit(X.iloc[train], y.iloc[train])
        probas[test] += m.predict_proba(X.iloc[test])[:, 1]; comptes[test] += 1
    return probas / comptes


def tableau_odds_ratios(modele_ajuste):
    """Odds ratios (exp des coefficients) de la régression logistique ajustée."""
    prep, lr = modele_ajuste.named_steps["prep"], modele_ajuste.named_steps["modele"]
    noms = prep.get_feature_names_out()
    t = pd.DataFrame({"terme": noms, "coef": lr.coef_[0]})
    t["odds_ratio"] = np.exp(t.coef)
    t["variable"] = t.terme.str.replace("num__", "", regex=False).str.replace("cat__", "", regex=False)
    return t.sort_values("odds_ratio", ascending=False).reset_index(drop=True)


def contributions(modele_ajuste, ligne):
    """Contribution (en log-odds) de chaque variable pour UN enfant : coefficient × valeur encodée."""
    prep, lr = modele_ajuste.named_steps["prep"], modele_ajuste.named_steps["modele"]
    z = prep.transform(ligne)[0] * lr.coef_[0]
    noms = prep.get_feature_names_out()
    out = {}
    for nom, val in zip(noms, z):
        if nom.startswith("num__"):
            cle = "age_mois"
        else:
            reste = nom[len("cat__"):]
            cle = next(v for v in VARS_CAT if reste.startswith(v + "_"))
        out[cle] = out.get(cle, 0.0) + float(val)
    return pd.Series(out)

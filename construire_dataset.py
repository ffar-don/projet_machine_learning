"""
Construction du dataset « enfants < 5 ans » à partir des tableaux agrégés publiés
(mémoire Yanogo, BFELTP 2023, CHUP-CDG, 2018-2022, n = 480).

MÉTHODE DE RECONSTITUTION
-------------------------
Les thèses ne publient pas les dossiers individuels. Pour chaque issue (décédé /
vivant), on reconstitue autant d'enfants que l'effectif publié, et pour chaque
variable on répartit les modalités EXACTEMENT selon les effectifs publiés (puis on
mélange aléatoirement, graine fixée).

=> Les distributions de chaque variable selon l'issue sont fidèles aux tableaux.
=> En revanche les variables sont tirées indépendamment les unes des autres au sein
   de chaque issue : les corrélations entre variables (ex. coma et convulsions)
   ne sont PAS connues et donc pas reproduites. À signaler dans le rapport.

L'âge n'est connu que par sa médiane et ses quartiles : il est généré par
interpolation linéaire de la fonction quantile (min 1 mois et max 59 mois supposés).

Usage :  python construire_dataset.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from donnees_sources import (AGE_MAX, AGE_MIN, AGE_QUARTILES, N_DECEDES,
                             N_VIVANTS, SOURCES_ENFANTS, SOURCES_GESTANTES)

GRAINE = 2026
DOSSIER = Path(__file__).parent / "data"


def generer_age(n, q, rng):
    """Âges (mois) dont la médiane et les quartiles correspondent à ceux publiés."""
    probas = np.array([0.0, 0.25, 0.50, 0.75, 1.0])
    valeurs = np.array([AGE_MIN, q["q1"], q["med"], q["q3"], AGE_MAX])
    u = (np.arange(n) + 0.5) / n                      # positions stratifiées
    age = np.interp(u, probas, valeurs)
    return rng.permutation(np.round(age).astype(int))


def construire_dataset(graine=GRAINE):
    rng = np.random.default_rng(graine)
    blocs = []
    for issue, n, cle_age in ((1, N_DECEDES, "deces"), (0, N_VIVANTS, "vivants")):
        bloc = {"deces": np.full(n, issue), "age_mois": generer_age(n, AGE_QUARTILES[cle_age], rng)}
        for var, info in SOURCES_ENFANTS.items():
            idx = 1 if issue == 1 else 2               # colonne décédés / vivants
            valeurs = np.concatenate([[m[0]] * m[idx] for m in info["modalites"]])
            assert len(valeurs) == n, f"{var}: {len(valeurs)} != {n}"
            bloc[var] = rng.permutation(valeurs)
        blocs.append(pd.DataFrame(bloc))
    df = pd.concat(blocs, ignore_index=True)
    df = df.sample(frac=1, random_state=graine).reset_index(drop=True)
    df.insert(0, "id_enfant", [f"E{i:03d}" for i in range(1, len(df) + 1)])
    return df


def verifier(df):
    """Vérifie que chaque effectif publié est retrouvé exactement dans le dataset."""
    for var, info in SOURCES_ENFANTS.items():
        obs = df.groupby([var, "deces"]).size().unstack(fill_value=0)
        for modalite, d, v in info["modalites"]:
            assert obs.loc[modalite, 1] == d and obs.loc[modalite, 0] == v, (var, modalite)
    for issue, cle in ((1, "deces"), (0, "vivants")):
        age = df.loc[df.deces == issue, "age_mois"]
        q = AGE_QUARTILES[cle]
        assert abs(age.median() - q["med"]) <= 1, (cle, age.median())
    return True


def tableau_sources():
    lignes = []
    for var, info in SOURCES_ENFANTS.items():
        for modalite, d, v in info["modalites"]:
            lignes.append({"variable": var, "libelle": info["libelle"], "modalite": modalite,
                           "deces": d, "vivants": v, "total": d + v,
                           "letalite_pct": round(100 * d / (d + v), 2), "source": info["source"]})
    return pd.DataFrame(lignes)


def dictionnaire():
    lignes = [
        {"variable": "id_enfant", "libelle": "Identifiant (fictif)", "type": "identifiant",
         "modalites": "E001 ... E480", "role": "non utilisée", "source": "-"},
        {"variable": "deces", "libelle": "Décès (1) / survie (0)", "type": "binaire",
         "modalites": "0 = vivant ; 1 = décédé", "role": "CIBLE", "source": "Tableaux III-VI"},
        {"variable": "age_mois", "libelle": "Âge en mois", "type": "numérique",
         "modalites": "1 à 59 (reconstitué à partir de médiane/quartiles)", "role": "explicative",
         "source": "Tableau III"},
    ]
    for var, info in SOURCES_ENFANTS.items():
        role = "explicative" if info["role"] == "explicative" else "exclue du modèle (variable de traitement)"
        lignes.append({"variable": var, "libelle": info["libelle"], "type": "catégorielle",
                       "modalites": " | ".join(m[0] for m in info["modalites"]),
                       "role": role, "source": info["source"]})
    return pd.DataFrame(lignes)


def tableau_gestantes():
    df = pd.DataFrame(SOURCES_GESTANTES,
                      columns=["groupe", "variable", "modalite", "effectif", "base_n", "source"])
    df["pourcentage"] = (100 * df.effectif / df.base_n).round(2)
    return df


if __name__ == "__main__":
    DOSSIER.mkdir(exist_ok=True)
    df = construire_dataset()
    verifier(df)
    df.to_csv(DOSSIER / "dataset_enfants_reconstruit.csv", index=False, encoding="utf-8-sig")
    tableau_sources().to_csv(DOSSIER / "tableaux_sources_enfants.csv", index=False, encoding="utf-8-sig")
    dictionnaire().to_csv(DOSSIER / "dictionnaire_variables.csv", index=False, encoding="utf-8-sig")
    tableau_gestantes().to_csv(DOSSIER / "tableaux_sources_gestantes.csv", index=False, encoding="utf-8-sig")
    print(f"Dataset enfants : {df.shape[0]} lignes x {df.shape[1]} colonnes "
          f"({int(df.deces.sum())} décédés / {int((1 - df.deces).sum())} vivants)")
    print("Vérification des effectifs publiés : OK")

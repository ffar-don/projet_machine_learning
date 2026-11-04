"""Exporte les données du projet dans un classeur Excel (.xlsx) et des CSV compatibles Excel français (séparateur « ; »).

Usage :  python exporter_excel.py
"""
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from construire_dataset import construire_dataset, dictionnaire, tableau_gestantes, tableau_sources

SORTIE = Path(__file__).parent / "excel"
POLICE = "Arial"

LISEZ_MOI = pd.DataFrame({"Lisez-moi": [
    "Données du projet ML - Paludisme chez les personnes vulnérables (Groupe 1, M2 Informatique UNZ)",
    "",
    "Dataset_enfants : 480 enfants de moins de 5 ans RECONSTITUÉS à partir des tableaux publiés (Yanogo, BFELTP 2023, CHUP-CDG 2018-2022).",
    "   deces = 1 (décédé) / 0 (vivant). Chaque effectif par modalité correspond exactement au tableau publié.",
    "   Attention : les variables sont supposées indépendantes entre elles au sein de chaque issue (données non individuelles).",
    "Dictionnaire : description de chaque variable (type, modalités, rôle dans le modèle).",
    "Sources_enfants : effectifs publiés (décédés / vivants) et létalité par modalité.",
    "Sources_gestantes : effectifs publiés pour 100 femmes enceintes (Youl, CHU-YO 2020), toutes atteintes de paludisme.",
]})


def mettre_en_forme(ws, largeur_max=45):
    en_tete = PatternFill("solid", start_color="1F4E78")
    for cell in ws[1]:
        cell.font = Font(name=POLICE, bold=True, color="FFFFFF")
        cell.fill = en_tete
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for ligne in ws.iter_rows(min_row=2):
        for cell in ligne:
            cell.font = Font(name=POLICE, size=10)
    for i, col in enumerate(ws.columns, start=1):
        longueur = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[get_column_letter(i)].width = min(max(longueur + 2, 10), largeur_max)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def main():
    SORTIE.mkdir(exist_ok=True)
    feuilles = {
        "Lisez-moi": LISEZ_MOI,
        "Dataset_enfants": construire_dataset(),
        "Dictionnaire": dictionnaire(),
        "Sources_enfants": tableau_sources(),
        "Sources_gestantes": tableau_gestantes(),
    }
    chemin = SORTIE / "donnees_projet_paludisme.xlsx"
    with pd.ExcelWriter(chemin, engine="openpyxl") as w:
        for nom, t in feuilles.items():
            t.to_excel(w, sheet_name=nom, index=False)
        for nom in feuilles:
            ws = w.sheets[nom]
            mettre_en_forme(ws, largeur_max=120 if nom == "Lisez-moi" else 45)
            if nom == "Lisez-moi":
                ws.auto_filter.ref = None
    # CSV pour Excel français : séparateur ';', virgule décimale, UTF-8 avec BOM
    for nom, t in list(feuilles.items())[1:]:
        t.to_csv(SORTIE / f"{nom.lower()}_excel.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print("Fichiers créés dans", SORTIE)


if __name__ == "__main__":
    main()

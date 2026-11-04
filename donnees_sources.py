"""
Données sources du projet (tableaux publiés dans les documents fournis).

Aucune donnée individuelle n'est publiée dans les thèses : on ne dispose que de
TABLEAUX AGRÉGÉS. Ce module les recopie tels quels, avec leur référence, afin que
chaque chiffre du projet soit traçable.

Structure pour les enfants (mémoire Yanogo, BFELTP 2023, n = 480) :
    "nom_variable": {
        "libelle": ..., "source": "Tableau X",
        "role": "explicative" | "exclue",
        "modalites": [(modalité, nb_décédés, nb_vivants), ...]
    }
Effectifs : décédés = 195, vivants = 285.
"""

N_DECEDES = 195
N_VIVANTS = 285

# Âge (mois) : seules la médiane et les quartiles sont publiés (Tableau III)
# (décédés : 12 [9-36] ; vivants : 19 [10-48]).
AGE_QUARTILES = {
    "deces":   {"q1": 9.0,  "med": 12.0, "q3": 36.0},
    "vivants": {"q1": 10.0, "med": 19.0, "q3": 48.0},
}
AGE_MIN, AGE_MAX = 1, 59  # hypothèse : enfants de 1 à 59 mois (< 5 ans)

SOURCES_ENFANTS = {
    # ---------------- Tableau III : socio-démographique ----------------
    "sexe": {"libelle": "Sexe", "source": "Tableau III", "role": "explicative",
             "modalites": [("Masculin", 93, 158), ("Féminin", 102, 127)]},
    "taille_famille": {"libelle": "Taille de la famille", "source": "Tableau III", "role": "explicative",
             "modalites": [("< 3 membres", 43, 81), ("3 à 5 membres", 111, 143), ("> 5 membres", 41, 61)]},
    "zone": {"libelle": "Zone de provenance", "source": "Tableau III", "role": "explicative",
             "modalites": [("Urbaine", 113, 232), ("Rurale", 82, 53)]},
    "instruction_mere": {"libelle": "Instruction de la mère", "source": "Tableau III", "role": "explicative",
             "modalites": [("Universitaire", 7, 35), ("Secondaire", 8, 69), ("Primaire", 33, 41), ("Analphabète", 147, 140)]},
    "instruction_pere": {"libelle": "Instruction du père", "source": "Tableau III", "role": "explicative",
             "modalites": [("Universitaire", 12, 76), ("Secondaire", 19, 44), ("Primaire", 28, 53), ("Analphabète", 136, 112)]},
    "distance_chup": {"libelle": "Distance domicile - CHUP-CDG", "source": "Tableau III", "role": "explicative",
             "modalites": [("Proche", 85, 222), ("Loin", 76, 32), ("Très loin", 34, 31)]},
    "richesse": {"libelle": "Niveau de richesse du ménage", "source": "Tableau III", "role": "explicative",
             "modalites": [("Moyen", 47, 146), ("Riche", 1, 2), ("Pauvre", 147, 137)]},
    # ---------------- Tableau IV : clinique ----------------
    "malnutrition": {"libelle": "Malnutrition", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Normal", 129, 236), ("Modérée", 23, 15), ("Sévère", 43, 34)]},
    "temperature": {"libelle": "Température à l'admission", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Normale", 13, 11), ("Antécédent de fièvre", 45, 160), ("Fièvre > 38 °C", 137, 114)]},
    "anemie_clinique": {"libelle": "Anémie clinique (pâleur)", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Normale", 32, 100), ("Pâleur modérée", 76, 136), ("Pâleur sévère", 87, 49)]},
    "ictere": {"libelle": "Ictère", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Absent", 131, 220), ("Sub-ictère", 33, 28), ("Ictère franc", 31, 37)]},
    "coma": {"libelle": "Coma", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 86, 254), ("Oui", 109, 31)]},
    "convulsion": {"libelle": "Convulsions", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 87, 219), ("Oui", 108, 66)]},
    "lethargie": {"libelle": "Léthargie", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 42, 96), ("Oui", 153, 189)]},
    "vomissement": {"libelle": "Vomissements", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 66, 158), ("Oui", 129, 127)]},
    "prostration": {"libelle": "Prostration", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 19, 102), ("Oui", 176, 183)]},
    "choc": {"libelle": "Choc / collapsus cardiovasculaire", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 65, 200), ("Oui", 130, 85)]},
    "oap": {"libelle": "Œdème aigu du poumon (OAP)", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 167, 274), ("Oui", 28, 11)]},
    "detresse_respiratoire": {"libelle": "Détresse respiratoire", "source": "Tableau IV", "role": "explicative",
             "modalites": [("Non", 48, 197), ("Oui", 147, 88)]},
    # ---------------- Tableau V : biologie ----------------
    "hemoglobine": {"libelle": "Taux d'hémoglobine", "source": "Tableau V", "role": "explicative",
             "modalites": [("Normal", 18, 49), ("Anémie légère", 30, 27), ("Anémie modérée", 60, 109), ("Anémie sévère", 87, 100)]},
    "acidose": {"libelle": "Acidose métabolique", "source": "Tableau V", "role": "explicative",
             "modalites": [("Non", 92, 237), ("Oui", 103, 48)]},
    "parasitemie": {"libelle": "Parasitémie", "source": "Tableau V", "role": "explicative",
             "modalites": [("Basse", 93, 175), ("Hyperparasitémie", 102, 110)]},
    "glycemie": {"libelle": "Glycémie", "source": "Tableau V", "role": "explicative",
             "modalites": [("Normale", 45, 154), ("Hypoglycémie", 122, 118), ("Hyperglycémie", 28, 13)]},
    "hemoglobinurie": {"libelle": "Hémoglobinurie", "source": "Tableau V", "role": "explicative",
             "modalites": [("Non", 140, 268), ("Oui", 55, 17)]},
    "insuffisance_renale": {"libelle": "Insuffisance rénale", "source": "Tableau V", "role": "explicative",
             "modalites": [("Non", 117, 249), ("Oui", 78, 36)]},
    # ---------------- Tableau VI : traitement (EXCLUES du modèle) ----------------
    "atcd_cps": {"libelle": "Antécédent de chimioprévention (CPS)", "source": "Tableau VI", "role": "explicative",
             "modalites": [("Non", 34, 58), ("Oui", 161, 227)]},
    "indication_transfusion": {"libelle": "Indication de transfusion", "source": "Tableau VI", "role": "exclue",
             "modalites": [("Non", 100, 184), ("Oui", 95, 101)]},
    "transfusion": {"libelle": "Transfusion réalisée", "source": "Tableau VI", "role": "exclue",
             "modalites": [("Non transfusé", 172, 186), ("Transfusé", 23, 99)]},
}

# Modalité de référence (la moins à risque) pour l'interprétation des odds ratios.
REFERENCES = {
    "sexe": "Masculin", "taille_famille": "< 3 membres", "zone": "Urbaine",
    "instruction_mere": "Universitaire", "instruction_pere": "Universitaire",
    "distance_chup": "Proche", "richesse": "Moyen ou riche",
    "malnutrition": "Normal", "temperature": "Normale", "anemie_clinique": "Normale",
    "ictere": "Absent", "coma": "Non", "convulsion": "Non", "lethargie": "Non",
    "vomissement": "Non", "prostration": "Non", "choc": "Non", "oap": "Non",
    "detresse_respiratoire": "Non", "hemoglobine": "Normal", "acidose": "Non",
    "parasitemie": "Basse", "glycemie": "Normale", "hemoglobinurie": "Non",
    "insuffisance_renale": "Non", "atcd_cps": "Non",
}

# ======================================================================
# COMPLÉMENT B : femmes enceintes (thèse Youl, CHU-YO, 2020, n = 100)
# Toutes les patientes ont un paludisme (40 graves, 60 simples) : il n'existe
# ni groupe témoin ni croisement avec la gravité -> analyse DESCRIPTIVE seulement.
# ======================================================================
SOURCES_GESTANTES = [
    # (groupe, variable, modalité, effectif, base_n, source)
    ("Diagnostic", "Forme clinique", "Paludisme simple", 60, 100, "Résultats 5.3.4"),
    ("Diagnostic", "Forme clinique", "Paludisme grave", 40, 100, "Résultats 5.3.4"),
    ("Diagnostic", "Test positif", "Goutte épaisse positive", 56, 100, "Résultats 5.3.4"),
    ("Diagnostic", "Test positif", "TDR positif", 44, 100, "Résultats 5.3.4"),
    ("Profession", "Profession", "Femmes au foyer", 54, 100, "Tableau I"),
    ("Profession", "Profession", "Commerçantes", 17, 100, "Tableau I"),
    ("Profession", "Profession", "Élèves / étudiantes", 12, 100, "Tableau I"),
    ("Profession", "Profession", "Fonctionnaires", 9, 100, "Tableau I"),
    ("Profession", "Profession", "Couturières", 6, 100, "Tableau I"),
    ("Profession", "Profession", "Sans profession", 2, 100, "Tableau I"),
    ("Résidence", "Résidence", "Ouagadougou", 70, 100, "Résultats 5.2.4"),
    ("Résidence", "Résidence", "Hors Ouagadougou", 30, 100, "Résultats 5.2.4"),
    ("Instruction", "Niveau d'instruction", "Non scolarisées", 48, 100, "Tableau III"),
    ("Instruction", "Niveau d'instruction", "Primaire", 18, 100, "Tableau III"),
    ("Instruction", "Niveau d'instruction", "Secondaire", 27, 100, "Tableau III"),
    ("Instruction", "Niveau d'instruction", "Supérieur", 7, 100, "Tableau III"),
    ("Parité", "Parité", "Nullipare", 47, 100, "Tableau IV"),
    ("Parité", "Parité", "Primipare", 26, 100, "Tableau IV"),
    ("Parité", "Parité", "Paucipare", 15, 100, "Tableau IV"),
    ("Parité", "Parité", "Multipare", 9, 100, "Tableau IV"),
    ("Parité", "Parité", "Grande multipare", 3, 100, "Tableau IV"),
    ("Prévention", "Au moins 1 CPN", "Oui", 77, 100, "Tableau V"),
    ("Prévention", "Au moins 1 CPN", "Non", 23, 100, "Tableau V"),
    ("Prévention", "Vaccin antitétanique (VAT)", "Oui", 75, 100, "Tableau V"),
    ("Prévention", "Vaccin antitétanique (VAT)", "Non", 25, 100, "Tableau V"),
    ("Prévention", "Sulfadoxine-pyriméthamine (TPI)", "Oui", 66, 100, "Tableau V"),
    ("Prévention", "Sulfadoxine-pyriméthamine (TPI)", "Non", 34, 100, "Tableau V"),
    ("Prévention", "Moustiquaire imprégnée (MILDA)", "Oui", 43, 100, "Tableau V"),
    ("Prévention", "Moustiquaire imprégnée (MILDA)", "Non", 57, 100, "Tableau V"),
    ("Grossesse", "Trimestre du diagnostic", "1er trimestre", 8, 100, "Tableau VII"),
    ("Grossesse", "Trimestre du diagnostic", "2e trimestre", 20, 100, "Tableau VII"),
    ("Grossesse", "Trimestre du diagnostic", "3e trimestre", 72, 100, "Tableau VII"),
    ("Saison", "Mois du diagnostic", "Juillet", 18, 100, "Tableau VIII"),
    ("Saison", "Mois du diagnostic", "Août", 29, 100, "Tableau VIII"),
    ("Saison", "Mois du diagnostic", "Septembre", 22, 100, "Tableau VIII"),
    ("Saison", "Mois du diagnostic", "Octobre", 11, 100, "Tableau VIII"),
    ("Saison", "Mois du diagnostic", "Novembre", 12, 100, "Tableau VIII"),
    ("Saison", "Mois du diagnostic", "Décembre", 8, 100, "Tableau VIII"),
    ("Pronostic", "Anémie (Hb)", "Légère [10-11[ g/dl", 17, 100, "Tableau XIII"),
    ("Pronostic", "Anémie (Hb)", "Modérée [7-10[ g/dl", 32, 100, "Tableau XIII"),
    ("Pronostic", "Anémie (Hb)", "Sévère < 7 g/dl", 27, 100, "Tableau XIII"),
    ("Pronostic", "Anémie (Hb)", "Pas d'anémie", 24, 100, "Tableau XIII (déduit : 100 - 76)"),
    ("Pronostic", "Évolution maternelle", "Favorable", 98, 100, "Résultats 5.4.4"),
    ("Pronostic", "Évolution maternelle", "Décès maternel", 2, 100, "Résultats 5.4.5"),
    ("Pronostic fœtal", "Issue de la grossesse", "Sans complication", 44, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "Accouchement prématuré", 19, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "Faible poids de naissance", 13, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "Avortement", 7, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "Mort fœtale in utero", 6, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "RPM", 5, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "Souffrance fœtale aiguë", 4, 104, "Tableau XIV"),
    ("Pronostic fœtal", "Issue de la grossesse", "Mort fœtale (autre)", 2, 104, "Tableau XIV"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Pâleur conjonctivale sévère", 22, 40, "Tableau X"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Anémie sévère", 27, 40, "Tableau X (la thèse indique 35,5 % : incohérent avec n=40)"),
    ("Signes de gravité (n=40)", "Signes de gravité", "État de choc", 5, 40, "Tableau X"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Trouble de conscience", 5, 40, "Tableau X"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Tachycardie / dyspnée", 4, 40, "Tableau X"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Ictère", 3, 40, "Tableau X"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Convulsions répétées", 1, 40, "Tableau X"),
    ("Signes de gravité (n=40)", "Signes de gravité", "Insuffisance rénale fonctionnelle", 1, 40, "Tableau X"),
]

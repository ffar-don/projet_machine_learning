"""
Application Streamlit : IHM du projet « Risque de décès par paludisme chez l'enfant
de moins de 5 ans » (+ complément descriptif sur les femmes enceintes).

Lancer :  streamlit run app.py
"""
import json

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from donnees_sources import SOURCES_ENFANTS
from modele import (CHEMIN_METRIQUES, CHEMIN_MODELE, LIBELLES, RACINE, VARS_CAT,
                    VARS_NUM, charger_donnees, contributions, modalites,
                    tableau_odds_ratios)

st.set_page_config(page_title="Paludisme - risque chez les personnes vulnérables",
                   page_icon="🦟", layout="wide")


# ------------------------------------------------------------------ chargement
@st.cache_resource
def charger_modele():
    if not CHEMIN_MODELE.exists():          # entraînement automatique au premier lancement
        import entrainer_modele
        entrainer_modele.main()
    return joblib.load(CHEMIN_MODELE)


@st.cache_data
def charger_tables():
    enfants = pd.read_csv(RACINE / "data" / "tableaux_sources_enfants.csv", encoding="utf-8-sig")
    gestantes = pd.read_csv(RACINE / "data" / "tableaux_sources_gestantes.csv", encoding="utf-8-sig")
    return charger_donnees(), enfants, gestantes


modele = charger_modele()
df, t_enfants, t_gestantes = charger_tables()
metriques = json.loads(CHEMIN_METRIQUES.read_text(encoding="utf-8"))

# ------------------------------------------------------------------ en-tête
st.title("🦟 ESTIMATION DU RISQUE DE DECES CHEZ LES ENFANTS ATTEINTS DE PALUDISME")
st.caption("Projet de Machine Learning - M2 Informatique, UNZ - Groupe 1 · "
           "Enfants de moins de 5 ans (modèle) · Femmes enceintes (analyse descriptive)")
st.warning("**Outil pédagogique.** Il a été construit à partir de tableaux publiés dans des thèses "
           "(pas de dossiers individuels). Il ne remplace en aucun cas l'avis d'un professionnel de santé.",
           icon="⚠️")

onglets = st.tabs(["👶 Prédiction (enfant < 5 ans)", "📊 Exploration des données",
                   "🤰 Femmes enceintes (complément)", "ℹ️ Méthode et limites"])

# ------------------------------------------------------------------ onglet 1
with onglets[0]:
    st.subheader("Estimer le risque de décès d'un enfant hospitalisé pour paludisme")
    seuil = st.slider("Seuil de décision (probabilité à partir de laquelle l'enfant est classé « à haut risque »)",
                      0.10, 0.90, float(metriques["seuil"]), 0.01,
                      help="Seuil bas = on détecte plus d'enfants à risque (rappel élevé) mais avec plus de fausses alertes.")
    saisie = {}
    with st.expander("1. Contexte social et antécédents", expanded=True):
        c = st.columns(4)
        saisie["age_mois"] = c[0].slider("Âge (mois)", 1, 59, 18)
        for i, v in enumerate(["sexe", "taille_famille", "zone", "instruction_mere", "instruction_pere",
                               "distance_chup", "richesse", "atcd_cps"]):
            saisie[v] = c[(i + 1) % 4].selectbox(LIBELLES[v], modalites(df, v), key=v)
    with st.expander("2. Signes cliniques à l'admission", expanded=True):
        c = st.columns(4)
        for i, v in enumerate(["malnutrition", "temperature", "anemie_clinique", "ictere", "coma", "convulsion",
                               "lethargie", "vomissement", "prostration", "choc", "oap", "detresse_respiratoire"]):
            saisie[v] = c[i % 4].selectbox(LIBELLES[v], modalites(df, v), key=v)
    with st.expander("3. Examens biologiques", expanded=True):
        c = st.columns(4)
        for i, v in enumerate(["hemoglobine", "acidose", "parasitemie", "glycemie",
                               "hemoglobinurie", "insuffisance_renale"]):
            saisie[v] = c[i % 4].selectbox(LIBELLES[v], modalites(df, v), key=v)

    ligne = pd.DataFrame([saisie])[VARS_NUM + VARS_CAT]
    proba = float(modele.predict_proba(ligne)[0, 1])
    haut_risque = proba >= seuil

    st.divider()
    g, d = st.columns([1, 2])
    with g:
        st.metric("Probabilité estimée de décès", f"{proba:.1%}")
        st.progress(min(proba, 1.0))
        if haut_risque:
            st.error(f"**Risque élevé** (probabilité ≥ {seuil:.0%}) : surveillance rapprochée recommandée.")
        else:
            st.success(f"**Risque plus faible** (probabilité < {seuil:.0%}).")
        st.caption(f"La probabilité reflète une fréquence de décès de {metriques['n_deces'] / metriques['n']:.0%} "
                   "dans l'échantillon d'apprentissage ; elle n'est pas transposable telle quelle à une autre population.")
    with d:
        contrib = contributions(modele, ligne)
        contrib = contrib[contrib.abs() > 0.05].sort_values(key=abs, ascending=False).head(10).sort_values()
        if contrib.empty:
            st.info("Aucun facteur ne s'écarte sensiblement du profil de référence.")
        else:
            etiquettes = [f"{LIBELLES[k]} : {saisie[k]}" if k != "age_mois" else f"Âge : {saisie[k]} mois"
                          for k in contrib.index]
            fig = go.Figure(go.Bar(x=contrib.values, y=etiquettes, orientation="h",
                                   marker_color=["#2e8b57" if x < 0 else "#c0392b" for x in contrib.values]))
            fig.update_layout(title="Facteurs qui pèsent le plus dans l'estimation",
                              xaxis_title="← diminue le risque | augmente le risque → (log-odds)",
                              height=420, margin=dict(l=10, r=10, t=50, b=10))
            st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ onglet 2
with onglets[1]:
    st.subheader("Létalité observée selon chaque facteur (480 enfants, CHUP-CDG 2018-2022)")
    choix = st.selectbox("Variable", list(SOURCES_ENFANTS), format_func=lambda v: LIBELLES[v])
    t = t_enfants[t_enfants.variable == choix]
    letalite_globale = 100 * metriques["n_deces"] / metriques["n"]
    fig = go.Figure(go.Bar(x=t.modalite, y=t.letalite_pct, text=[f"{p:.1f} %<br>(n={n})" for p, n in zip(t.letalite_pct, t.total)],
                           textposition="outside", marker_color="#c0392b"))
    fig.add_hline(y=letalite_globale, line_dash="dash", annotation_text=f"Létalité globale {letalite_globale:.1f} %")
    fig.update_layout(yaxis_title="Létalité (%)", yaxis_range=[0, 100], height=420, margin=dict(t=30))
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Source : {t.source.iloc[0]} du mémoire de Yanogo (BFELTP, 2023). Chiffres exacts des tableaux publiés.")

    st.subheader("Odds ratios du modèle (régression logistique)")
    orr = tableau_odds_ratios(modele)
    orr = orr[orr.variable != "age_mois"].copy()
    orr["odds_ratio"] = orr.odds_ratio.round(2)
    st.dataframe(orr[["variable", "odds_ratio"]].rename(columns={"variable": "Facteur_modalité (vs référence)", "odds_ratio": "Odds ratio"}),
                 hide_index=True, width="stretch", height=300)

# ------------------------------------------------------------------ onglet 3
with onglets[2]:
    st.subheader("Paludisme et grossesse - CHU Yalgado Ouédraogo (juillet-décembre 2020)")
    st.info("**Pourquoi pas de modèle prédictif ici ?** La source ne contient que 100 patientes toutes atteintes "
            "de paludisme (60 simples, 40 graves), sans groupe témoin et sans tableau croisant les facteurs avec la gravité. "
            "Un modèle serait donc impossible à justifier : on présente le profil descriptif.", icon="ℹ️")
    gest = t_gestantes
    k = st.columns(5)
    def pct(var, mod): return gest[(gest.variable == var) & (gest.modalite == mod)].pourcentage.iloc[0]
    k[0].metric("Paludisme grave", f"{pct('Forme clinique', 'Paludisme grave'):.0f} %")
    k[1].metric("Diagnostic au 3e trimestre", f"{pct('Trimestre du diagnostic', '3e trimestre'):.0f} %")
    k[2].metric("Dorment sous MILDA", f"{pct('Moustiquaire imprégnée (MILDA)', 'Oui'):.0f} %")
    k[3].metric("Ont reçu le TPI (SP)", f"{pct('Sulfadoxine-pyriméthamine (TPI)', 'Oui'):.0f} %")
    k[4].metric("Décès maternel", f"{pct('Évolution maternelle', 'Décès maternel'):.0f} %")
    variable = st.selectbox("Distribution à afficher", list(dict.fromkeys(gest.variable)))
    t = gest[gest.variable == variable]
    fig = go.Figure(go.Bar(x=t.modalite, y=t.effectif, text=[f"{p:.0f} %" for p in t.pourcentage],
                           textposition="outside", marker_color="#2c7fb8"))
    fig.update_layout(yaxis_title=f"Effectif (base n = {int(t.base_n.iloc[0])})", height=400, margin=dict(t=30))
    st.plotly_chart(fig, width="stretch")
    st.caption("Source : thèse de Youl (2021). Attention : seules 43 % des patientes dormaient sous MILDA, mais sans groupe "
               "de femmes non malades on ne peut pas en déduire l'effet protecteur.")

# ------------------------------------------------------------------ onglet 4
with onglets[3]:
    st.subheader("Méthode")
    st.markdown(f"""
**Données.** Les thèses fournies ne publient que des tableaux agrégés. Le jeu de 480 enfants a été **reconstitué** :
pour chaque variable, les modalités sont réparties *exactement* selon les effectifs publiés (195 décédés, 285 vivants).

**Modèle.** Régression logistique (C = {metriques['C']}), choisie pour sa lisibilité (odds ratios), sa continuité avec le cours
et la méthode des thèses sources. Comparée en validation croisée à un arbre de décision, une forêt aléatoire, KNN, SVM et un
réseau de neurones (voir le notebook).

**Seuil.** {metriques['seuil']:.2f} (et non 0,5) : en santé, manquer un enfant à haut risque coûte plus cher qu'une fausse alerte,
on privilégie donc le rappel.

**Performances (jeu de test, 20 %).** Exactitude {metriques['test']['accuracy']:.0%} · Précision {metriques['test']['precision']:.0%} ·
Rappel {metriques['test']['recall']:.0%} · F1 {metriques['test']['f1']:.0%} · AUC {metriques['test']['auc']:.2f}.
""")
    st.subheader("Limites à connaître")
    st.markdown("""
- **Les performances sont probablement surestimées.** Les variables sont tirées indépendamment au sein de chaque issue ;
  dans la réalité elles sont corrélées (un enfant en coma convulse souvent aussi) et apportent donc des informations redondantes.
  Ces chiffres mesurent la capacité du modèle à retrouver les associations publiées, **pas** une performance clinique.
- **Population hospitalière** (CHUP-CDG) : enfants déjà gravement malades, tous porteurs du paludisme.
- **Cible = décès**, pas sérologie ni infection.
- Prévalence du décès dans l'échantillon (41 %) probablement différente de celle de la population générale.
- Quelques incohérences dans les sources (ex. le résumé de la thèse attribue 68,29 % de décès à l'hypoglycémie, le Tableau V à l'hyperglycémie) :
  les effectifs des tableaux ont été retenus.
""")

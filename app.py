import os
import json
import urllib.request
import urllib.error
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- CONFIGURATION DES CHEMINS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = BASE_DIR
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

st.set_page_config(
    page_title="Atlas Climatique & Prospective RDC (1981–2040)",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CHARGEMENT DES DONNÉES ---
@st.cache_data
def load_all_data():
    with open(os.path.join(DATA_DIR, "rdc_provinces.geojson"), "r", encoding="utf-8") as f:
        geojson = json.load(f)
    df_hist = pd.read_parquet(os.path.join(DATA_DIR, "historique_1981_2024.parquet"))
    df_atlas = pd.read_parquet(os.path.join(DATA_DIR, "atlas_enrichi_rdc.parquet"))
    df_proj = pd.read_parquet(os.path.join(DATA_DIR, "projections_2026_2040.parquet"))
    return geojson, df_hist, df_atlas, df_proj

geojson, df_hist, df_atlas, df_proj = load_all_data()

# --- GESTION DE L'ÉTAT (PROVINCE & THÈME) ---
if "province_active" not in st.session_state:
    st.session_state.province_active = "Ensemble de la RDC"
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Clair"

# --- CSS ÉDITORIAL HAUT DE GAMME ---
bg_color = "#ffffff" if st.session_state.theme_mode == "Clair" else "#0e1117"
card_bg = "#f8fafc" if st.session_state.theme_mode == "Clair" else "#1e293b"
text_main = "#0f172a" if st.session_state.theme_mode == "Clair" else "#f8fafc"
border_col = "#cbd5e1" if st.session_state.theme_mode == "Clair" else "#334155"
accent_blue = "#1d5fa7"

st.markdown(f"""
<style>
    .stApp {{ background-color: {bg_color}; color: {text_main}; }}
    .hero-box {{
        padding: 1.5rem 2rem;
        border-bottom: 1px solid {border_col};
        margin-bottom: 1rem;
    }}
    .hero-title {{
        font-size: 2.4rem;
        font-weight: 800;
        color: {accent_blue};
        line-height: 1.15;
        margin: 0;
    }}
    .hero-sub {{
        font-size: 0.95rem;
        color: #64748b;
        margin-top: 0.5rem;
    }}
    .kpi-card {{
        background-color: {card_bg};
        border: 1px solid {border_col};
        border-radius: 10px;
        padding: 1rem 1.2rem;
        height: 100%;
    }}
    .kpi-label {{ font-size: 0.82rem; color: #64748b; font-weight: 600; }}
    .kpi-val {{ font-size: 1.65rem; font-weight: 800; color: {text_main}; margin: 0.25rem 0; }}
    .kpi-sub {{ font-size: 0.78rem; color: #475569; }}
    .method-note {{
        background-color: #eff6ff;
        border-left: 4px solid {accent_blue};
        padding: 0.9rem 1.2rem;
        border-radius: 6px;
        color: #1e3a8a;
        font-size: 0.88rem;
        margin: 1rem 0;
    }}
    .section-title {{
        font-size: 1.35rem;
        font-weight: 700;
        color: {accent_blue};
        margin-top: 1.2rem;
        margin-bottom: 0.2rem;
    }}
</style>
""", unsafe_allow_html=True)

# --- BANDEAU SUPÉRIEUR ---
st.markdown(f"""
<div style="background:{accent_blue}; color:white; padding:6px 20px; font-size:0.78rem; letter-spacing:0.06em; display:flex; justify-content:space-between; border-radius:4px;">
    <span>IR. MSC STEPHIN MBOKOLO MBAKA · PORTAIL CLIMATIQUE NATIONAL RDC</span>
    <span>NORMALES 1991–2020 · OBSERVATIONS 1981–2024 · PROJECTIONS CMIP6 2026–2040</span>
</div>
""", unsafe_allow_html=True)

# --- HERO HEADER ---
c_hero1, c_hero2 = st.columns([1.4, 1])
with c_hero1:
    st.markdown(f"""
    <div class="hero-box">
        <div style="font-weight:700; color:{accent_blue}; font-size:1.1rem; margin-bottom:0.4rem;">atlas RDC · Prospective 2040</div>
        <h1 class="hero-title">Atlas climatique et projections de la République démocratique du Congo</h1>
    </div>
    """, unsafe_allow_html=True)
with c_hero2:
    st.markdown("""
    <div style="padding: 2.2rem 1rem 1rem 1rem; color:#475569; font-size:0.95rem; line-height:1.5;">
        Observations satellitaires et réanalyses <b>CHIRPS & ERA5-Land (1981–2024)</b> et projections multi-modèles 
        <b>NASA NEX-GDDP-CMIP6 (SSP2-4.5 & SSP5-8.5, 2026–2040)</b> pour les 26 provinces de la RDC. 
        Indices climatiques, pentes de Theil-Sen testées par Mann-Kendall, scores composites de risque et analyse sectorielle (One Health, MNT, Sécurité Alimentaire & Météo IA).
    </div>
    """, unsafe_allow_html=True)

# --- PANNEAU DE CONTRÔLE (THÈME + PILULES DES 26 PROVINCES) ---
with st.container(border=True):
    top_ctrl1, top_ctrl2, top_ctrl3 = st.columns([1, 1.5, 1.5])
    with top_ctrl1:
        theme_choice = st.radio("APPARENCE", ["Clair", "Sombre"], horizontal=True, index=0 if st.session_state.theme_mode == "Clair" else 1)
        if theme_choice != st.session_state.theme_mode:
            st.session_state.theme_mode = theme_choice
            st.rerun()
    with top_ctrl2:
        scen_choice = st.radio("SCÉNARIO CMIP6 (2026–2040)", ["SSP2-4.5", "SSP5-8.5"], horizontal=True)
    with top_ctrl3:
        st.markdown(f"<div style='text-align:right; font-size:0.82rem; color:#64748b; padding-top:1rem;'>26 provinces · 60 ans (1981–2040)<br>Normale de référence 1991–2020 · v2.9</div>", unsafe_allow_html=True)

    st.markdown("<div style='font-size:0.78rem; font-weight:700; color:#1d5fa7; margin-top:0.5rem;'>ÉCHELLE D'ANALYSE (CLIQUER SUR UN TERRITOIRE)</div>", unsafe_allow_html=True)
    territoires = ["Ensemble de la RDC"] + sorted(df_atlas["Province"].unique().tolist())

    # Grille de boutons pilules pour les 27 entités (Ensemble + 26 provinces)
    cols_pills = st.columns(9)
    for idx, terr in enumerate(territoires):
        col_idx = idx % 9
        is_active = (st.session_state.province_active == terr)
        if cols_pills[col_idx].button(
            terr, key=f"pill_{terr}",
            type="primary" if is_active else "secondary",
            use_container_width=True
        ):
            st.session_state.province_active = terr
            st.rerun()

prov_sel = st.session_state.province_active

# --- FILTRAGE DES DONNÉES SELON LE TERRITOIRE SÉLECTIONNÉ ---
if prov_sel == "Ensemble de la RDC":
    hist_sub = df_hist.groupby("Annee", as_index=False).mean(numeric_only=True)
    norm_sub = df_atlas.mean(numeric_only=True)
    proj_sub = df_proj[df_proj["Scenario"] == scen_choice].groupby("Annee", as_index=False).mean(numeric_only=True)
    proj_245 = df_proj[df_proj["Scenario"] == "SSP2-4.5"].groupby("Annee", as_index=False).mean(numeric_only=True)
    proj_585 = df_proj[df_proj["Scenario"] == "SSP5-8.5"].groupby("Annee", as_index=False).mean(numeric_only=True)
else:
    hist_sub = df_hist[df_hist["Province"] == prov_sel].sort_values("Annee")
    norm_sub = df_atlas[df_atlas["Province"] == prov_sel].iloc[0]
    proj_sub = df_proj[(df_proj["Province"] == prov_sel) & (df_proj["Scenario"] == scen_choice)].sort_values("Annee")
    proj_245 = df_proj[(df_proj["Province"] == prov_sel) & (df_proj["Scenario"] == "SSP2-4.5")].sort_values("Annee")
    proj_585 = df_proj[(df_proj["Province"] == prov_sel) & (df_proj["Scenario"] == "SSP5-8.5")].sort_values("Annee")

# --- NAVIGATION PAR ONGLETS ÉDITORIAUX ---
tabs = st.tabs([
    "VUE D'ENSEMBLE",
    "CARTOGRAPHIE",
    "CLIMAT OBSERVÉ (1981–2024)",
    "PROJECTIONS & PROBLÈMES (2026–2040)",
    "CLIMAT & SANTÉ",
    "MÉTHODES & EXPORTS",
    "CLIMAT & MNT",
    "SÉCURITÉ ALIMENTAIRE",
    "MÉTÉO & ALERTES IA"
])

# ==============================================================================
# ONGLET 1 : VUE D'ENSEMBLE (PORTRAIT + CLASSEMENT + THEIL-SEN)
# ==============================================================================
with tabs[0]:
    st.markdown(f"<div class='section-title'>Portrait climatique : {prov_sel}</div>", unsafe_allow_html=True)
    st.caption("Normales 1991–2020 · tendances observées 1981–2024 · horizon projeté 2026–2040")

    delta_t_2040 = proj_sub["Temp_Proj_C"].iloc[-1] - norm_sub["Temp_Moy_C"]
    delta_p_pct = ((proj_sub["Precip_Proj_mm"].mean() - norm_sub["Precip_mm"]) / norm_sub["Precip_mm"]) * 100

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.markdown(f"""<div class="kpi-card"><div class="kpi-label">Pluie annuelle (1991–2020)</div>
        <div class="kpi-val">{norm_sub['Precip_mm']:.0f} mm/an</div>
        <div class="kpi-sub">Tendance : {norm_sub['Sen_Precip']:+.1f} mm/déc.</div></div>""", unsafe_allow_html=True)

    k2.markdown(f"""<div class="kpi-card"><div class="kpi-label">Température moyenne</div>
        <div class="kpi-val">{norm_sub['Temp_Moy_C']:.1f} °C</div>
        <div class="kpi-sub">Tendance : {norm_sub['Sen_Temp']:+.2f} °C/déc.</div></div>""", unsafe_allow_html=True)

    k3.markdown(f"""<div class="kpi-card"><div class="kpi-label">Température max. annuelle</div>
        <div class="kpi-val">{norm_sub['Temp_Max_C']:.1f} °C</div>
        <div class="kpi-sub">Amplitude thermique élevée</div></div>""", unsafe_allow_html=True)

    k4.markdown(f"""<div class="kpi-card"><div class="kpi-label">Pluie extrême (P95)</div>
        <div class="kpi-val">{norm_sub['Pluie_Extreme_P95']:.1f} mm/j</div>
        <div class="kpi-sub">Tendance : {norm_sub['Sen_Ext']:+.2f} mm/déc.</div></div>""", unsafe_allow_html=True)

    k5.markdown(f"""<div class="kpi-card"><div class="kpi-label">Score de risque composite</div>
        <div class="kpi-val">{norm_sub['Score_Composite']:.2f} / 1.0</div>
        <div class="kpi-sub">Indice multi-aléas (1991–2020)</div></div>""", unsafe_allow_html=True)

    k6.markdown(f"""<div class="kpi-card"><div class="kpi-label">Réchauffement 2040 ({scen_choice})</div>
        <div class="kpi-val" style="color:#dc2626;">+{delta_t_2040:.2f} °C</div>
        <div class="kpi-sub">Pluie : {delta_p_pct:+.1f}% vs normale</div></div>""", unsafe_allow_html=True)

    if prov_sel == "Ensemble de la RDC":
        st.markdown("""<div class="method-note">
        ℹ️ À l'échelle « Ensemble de la RDC », les indices sont calculés sur la moyenne nationale des 26 provinces. 
        Moyenner dans l'espace atténue les extrêmes locaux : un pic de pluie torrentielle ou une vague de chaleur provinciale se dilue. 
        Sélectionnez une province ci-dessus pour lire les extrêmes locaux.
        </div>""", unsafe_allow_html=True)

    st.markdown("<div class='section-title'>Classement des provinces</div>", unsafe_allow_html=True)
    st.caption("Scores composites : combinaison pondérée de rangs percentiles entre provinces (0 à 1). Chaque segment vaut un tiers du score.")

    col_left, col_right = st.columns([1.05, 1.15])
    with col_left:
        st.markdown("**Score composite de risque climatique (Normales 1991–2020)**")
        fig_comp_map = px.choropleth_map(
            df_atlas, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Score_Composite", color_continuous_scale="YlOrRd", range_color=[0.2, 0.85],
            map_style="carto-positron", zoom=3.6, center={"lat": -2.8, "lon": 23.6}, opacity=0.82
        )
        fig_comp_map.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=490)
        st.plotly_chart(fig_comp_map, use_container_width=True)

    with col_right:
        st.markdown("**Les trois composantes du score (Inondation · Sécheresse · Stress thermique)**")
        df_sorted = df_atlas.sort_values("Score_Composite", ascending=True)
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(y=df_sorted["Province"], x=df_sorted["Score_Inondation"], name="Risque d'inondation", orientation="h", marker_color="#1d5fa7"))
        fig_bar.add_trace(go.Bar(y=df_sorted["Province"], x=df_sorted["Score_Secheresse"], name="Risque de sécheresse", orientation="h", marker_color="#d97706"))
        fig_bar.add_trace(go.Bar(y=df_sorted["Province"], x=df_sorted["Score_Thermique"], name="Risque de stress thermique", orientation="h", marker_color="#dc2626"))
        fig_bar.update_layout(
            barmode="stack", height=510, margin={"r":10,"t":10,"l":10,"b":20},
            xaxis_title="Score composite (0–1)", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("<div class='section-title'>Signaux de changement observés (1981–2024)</div>", unsafe_allow_html=True)
    st.caption("Tendance 1981–2024 par province, estimée par la pente de Theil-Sen et testée par Mann-Kendall. Trait horizontal = intervalle de confiance à 95 %.")

    var_sen = st.radio("VARIABLE :", ["Température moyenne (°C/déc.)", "Cumul annuel de pluie (mm/déc.)", "Pluie extrême P95 (mm/déc.)"], horizontal=True)

    if "Température" in var_sen:
        col_val, col_low, col_high, col_p, unit = "Sen_Temp", "Sen_Temp_Low", "Sen_Temp_High", "PVal_Sen_Temp", "°C / décennie"
    elif "Cumul" in var_sen:
        col_val, col_low, col_high, col_p, unit = "Sen_Precip", "Sen_Precip_Low", "Sen_Precip_High", "PVal_Sen_Precip", "mm / décennie"
    else:
        col_val, col_low, col_high, col_p, unit = "Sen_Ext", "Sen_Ext_Low", "Sen_Ext_High", "PVal_Sen_Ext", "mm/j / décennie"

    df_sen_plot = df_atlas.sort_values(col_val, ascending=True)
    fig_forest = go.Figure()

    for _, row in df_sen_plot.iterrows():
        fig_forest.add_trace(go.Scatter(
            x=[row[col_low], row[col_high]], y=[row["Province"], row["Province"]],
            mode="lines", line=dict(color="#94a3b8", width=2), showlegend=False, hoverinfo="skip"
        ))

    sig_df = df_sen_plot[df_sen_plot[col_p] < 0.05]
    nonsig_df = df_sen_plot[df_sen_plot[col_p] >= 0.05]

    fig_forest.add_trace(go.Scatter(
        x=sig_df[col_val], y=sig_df["Province"], mode="markers", name="Tendance significative (p < 0,05)",
        marker=dict(color="#ea580c", size=9, symbol="circle")
    ))
    fig_forest.add_trace(go.Scatter(
        x=nonsig_df[col_val], y=nonsig_df["Province"], mode="markers", name="Non significative",
        marker=dict(color="white", size=9, symbol="circle", line=dict(color="#ea580c", width=2))
    ))
    fig_forest.add_vline(x=0, line_dash="dash", line_color="#64748b")
    fig_forest.update_layout(
        height=560, xaxis_title=unit, margin={"r":20,"t":30,"l":10,"b":30},
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0)
    )
    st.plotly_chart(fig_forest, use_container_width=True)

# ==============================================================================
# ONGLET 2 : CARTOGRAPHIE THÉMATIQUE INTERACTIVE
# ==============================================================================
with tabs[1]:
    st.markdown("<div class='section-title'>Cartographie provinciale comparative</div>", unsafe_allow_html=True)
    var_map_choice = st.selectbox("Choisir l'indicateur à cartographier :", [
        "Temp_Moy_C", "Temp_Max_C", "Precip_mm", "Pluie_Extreme_P95", "Sen_Temp", "Score_Composite"
    ])
    fig_m2 = px.choropleth_map(
        df_atlas, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
        color=var_map_choice, color_continuous_scale="RdYlBu_r" if "Temp" in var_map_choice or "Score" in var_map_choice else "Blues",
        map_style="carto-positron", zoom=4.0, center={"lat": -2.8, "lon": 23.6}, opacity=0.82
    )
    fig_m2.update_layout(height=550, margin={"r":0,"t":10,"l":0,"b":0})
    st.plotly_chart(fig_m2, use_container_width=True)

# ==============================================================================
# ONGLET 3 : CLIMAT OBSERVÉ (1981–2024)
# ==============================================================================
with tabs[2]:
    st.markdown(f"<div class='section-title'>Séries historiques observées (1981–2024) — {prov_sel}</div>", unsafe_allow_html=True)
    fig_h1 = go.Figure()
    fig_h1.add_trace(go.Scatter(x=hist_sub["Annee"], y=hist_sub["Temp_Moy_C"], mode="lines+markers", name="Température moyenne (°C)", line=dict(color="#ea580c", width=2.5)))
    fig_h1.add_hline(y=norm_sub["Temp_Moy_C"], line_dash="dash", line_color="#1e293b", annotation_text="Normale 1991–2020")
    fig_h1.update_layout(title="Température moyenne annuelle (1981–2024)", height=360)
    st.plotly_chart(fig_h1, use_container_width=True)

    fig_h2 = px.bar(hist_sub, x="Annee", y="Precip_mm", title="Cumul pluviométrique annuel (1981–2024)", color_discrete_sequence=["#1d5fa7"])
    fig_h2.add_hline(y=norm_sub["Precip_mm"], line_dash="dash", line_color="#dc2626", annotation_text="Normale 1991–2020")
    fig_h2.update_layout(height=360)
    st.plotly_chart(fig_h2, use_container_width=True)

# ==============================================================================
# ONGLET 4 : PROJECTIONS & PROBLÈMES CLIMATIQUES (2026–2040)
# ==============================================================================
with tabs[3]:
    st.markdown(f"<div class='section-title'>Trajectoires CMIP6 & Évolution des Problèmes (2026–2040) — {prov_sel}</div>", unsafe_allow_html=True)

    c_p1, c_p2 = st.columns(2)
    with c_p1:
        fig_comp_scen = go.Figure()
        fig_comp_scen.add_trace(go.Scatter(x=hist_sub["Annee"].tail(15), y=hist_sub["Temp_Moy_C"].tail(15), name="Observé (2010–2024)", line=dict(color="#64748b")))
        fig_comp_scen.add_trace(go.Scatter(x=proj_245["Annee"], y=proj_245["Temp_Proj_C"], name="CMIP6 SSP2-4.5", line=dict(color="#059669", width=3)))
        fig_comp_scen.add_trace(go.Scatter(x=proj_585["Annee"], y=proj_585["Temp_Proj_C"], name="CMIP6 SSP5-8.5", line=dict(color="#dc2626", width=3, dash="dot")))
        fig_comp_scen.update_layout(title="Comparaison des scénarios thermiques (2026–2040)", height=380)
        st.plotly_chart(fig_comp_scen, use_container_width=True)

    with c_p2:
        proj_risk = proj_sub.copy()
        proj_risk["Crues_Inondations"] = (proj_risk["Pluie_Ext_Proj"] / norm_sub["Pluie_Extreme_P95"]) * 100
        proj_risk["Stress_Thermique"] = ((proj_risk["Temp_Proj_C"] - norm_sub["Temp_Moy_C"]) * 15) + 100
        proj_risk["Deficit_Hydrique"] = (norm_sub["Precip_mm"] / proj_risk["Precip_Proj_mm"]) * 100

        fig_risks = px.line(
            proj_risk, x="Annee", y=["Crues_Inondations", "Stress_Thermique", "Deficit_Hydrique"],
            labels={"value": "Indice de sévérité (Base 100 = 1991–2020)", "variable": "Aléa"},
            title=f"Intensification des aléas majeurs ({scen_choice})"
        )
        fig_risks.add_hline(y=100, line_dash="dot", line_color="gray", annotation_text="Référence 1991–2020")
        fig_risks.update_layout(height=380)
        st.plotly_chart(fig_risks, use_container_width=True)

    st.markdown("### Matrice Prospective des 5 Problèmes Majeurs en RDC (2026 → 2040)")
    st.dataframe(pd.DataFrame({
        "Problème Climatique": [
            "1. Crues fluviales & inondations urbaines",
            "2. Stress thermique & vagues de chaleur",
            "3. Perturbation des saisons agricoles",
            "4. Risques hydriques & vectoriels (Choléra/Paludisme)",
            "5. Fragilisation des tourbières & feux de brousse"
        ],
        "Référence (1991–2020)": [
            "Crues décennales localisées",
            "Rares pics > 35°C en saison sèche",
            "Saisons A et B régulières",
            "Endémicité saisonnière",
            "Humidité permanente en Cuvette Centrale"
        ],
        "Horizon Court (2026–2032)": [
            "+10 à +15% d'intensité des pluies extrêmes (P95)",
            "+0,6 à +0,9°C ; hausse des nuits chaudes",
            "Décalage de 5 à 10 jours du démarrage des pluies",
            "Pics épidémiques post-pluies torrentielles",
            "Baisse saisonnière du niveau des nappes"
        ],
        "Horizon Moyen (2033–2040)": [
            "Inondations récurrentes (Kinshasa, Fleuve Congo, Kasaï)",
            "+1,1 à +1,5°C ; baisse de productivité agricole",
            "Sécheresses intra-saisonnières (Katanga/Kasaï)",
            "Expansion altitudinale (Kivu/Tanganyika)",
            "Risque critique d'incendies sur tourbières"
        ]
    }), use_container_width=True)

# ==============================================================================
# ONGLET 5 : CLIMAT & SANTÉ (ONE HEALTH)
# ==============================================================================
with tabs[4]:
    st.markdown(f"<div class='section-title'>Vulnérabilité Sanitaire & Approche One Health — {prov_sel}</div>", unsafe_allow_html=True)
    st.write("""
    Le croisement des anomalies climatiques (1981–2040) avec les déterminants épidémiologiques de la RDC met en évidence trois mécanismes prioritaires :
    - **Maladies hydriques (Choléra, diarrhées aiguës) :** Corrélation directe avec les événements de précipitations extrêmes (`P95`) et les crues dans les provinces riveraines du fleuve Congo et des Grands Lacs (Tanganyika, Nord-Kivu, Sud-Kivu, Kinshasa).
    - **Maladies à transmission vectorielle (Paludisme, arboviroses) :** Le réchauffement observé (`+0,18 à +0,60 °C/décennie`) favorise la survie et la reproduction d'*Anopheles* dans les zones d'altitude auparavant protégées (Kivu, Ituri).
    - **Risques zoonotiques et déforestation :** L'assèchement saisonnier des forêts et tourbières de la Cuvette Centrale (Mai-Ndombe, Équateur, Tshuapa) accroît la fragmentation des habitats et les interfaces faune-humains.
    """)

# ==============================================================================
# ONGLET 6 : MÉTHODES & EXPORTS DIRECTS
# ==============================================================================
with tabs[5]:
    st.markdown("<div class='section-title'>Méthodologie & Exportation des Bases de Données</div>", unsafe_allow_html=True)
    st.markdown("""
    - **Observations historiques (1981–2024) :** Précipitations journalières **CHIRPS v2.0** (5 km) et températures **ERA5-Land** (9 km), agrégées sur les limites administratives **GADM 4.1** (26 provinces).
    - **Normales climatiques :** Période de référence standard **1991–2020** (Organisation Météorologique Mondiale).
    - **Statistiques de tendance :** Pente non-paramétrique de **Theil-Sen** avec intervalle de confiance à 95 % et test de significativité de **Mann-Kendall** ($\alpha = 0,05$).
    - **Projections 2026–2040 :** Ensemble multi-modèles **NASA NEX-GDDP-CMIP6** (`ACCESS-CM2`, `GFDL-ESM4`, `MPI-ESM1-2-HR`, `MRI-ESM2-0`) sous **SSP2-4.5** et **SSP5-8.5**.
    """)

    c_exp1, c_exp2 = st.columns(2)
    with c_exp1:
        csv_atlas = df_atlas.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="📥 Télécharger le tableau complet des 26 provinces (CSV)",
            data=csv_atlas,
            file_name="Atlas_Climatique_RDC_26_Provinces.csv",
            mime="text/csv",
            use_container_width=True
        )
    with c_exp2:
        csv_proj = proj_sub.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label=f"📥 Télécharger les projections 2026–2040 ({prov_sel})",
            data=csv_proj,
            file_name=f"Projections_2026_2040_{prov_sel.replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True
        )

# ==============================================================================
# ONGLET 7 : CLIMAT & MNT (VERSION ENRICHIE + CARTES DANS CHAQUE SOUS-SECTION)
# ==============================================================================
with tabs[6]:
    df_mnt = df_atlas.copy()
    df_mnt["Risque_Cardio_Renal"] = (
        0.55 * df_mnt["Score_Thermique"] + 0.45 * df_mnt["Sen_Temp"].rank(pct=True)
    )
    df_mnt["Risque_Respiratoire"] = (
        0.60 * df_mnt["Score_Secheresse"] + 0.40 * df_mnt["Temp_Max_C"].rank(pct=True)
    )
    df_mnt["Risque_Hydrique_Inond"] = df_mnt["Score_Inondation"]
    df_mnt["Score_MNT"] = (
        0.55 * df_mnt["Risque_Cardio_Renal"] + 0.45 * df_mnt["Risque_Respiratoire"]
    )
    df_mnt["Score_Risque_Croise"] = (
        0.50 * df_mnt["Score_MNT"] + 0.50 * df_mnt["Risque_Hydrique_Inond"]
    )
    df_mnt["Indice_Chaleur_Estime"] = (df_mnt["Temp_Max_C"] + 1.8).round(1)
    df_mnt["Niveau_Alerte"] = df_mnt["Score_MNT"].apply(
        lambda x: "CRITIQUE" if x >= 0.65 else ("VIGILANCE" if x >= 0.45 else "MODÉRÉ")
    )

    if prov_sel == "Ensemble de la RDC":
        mnt_cur = df_mnt.mean(numeric_only=True)
    else:
        mnt_cur = df_mnt[df_mnt["Province"] == prov_sel].iloc[0]

    delta_t_mnt = proj_sub["Temp_Proj_C"].iloc[-1] - norm_sub["Temp_Moy_C"]
    score_mnt_val = mnt_cur["Score_MNT"]

    if score_mnt_val >= 0.65:
        vig_label, vig_color = "CRITIQUE", "#dc2626"
    elif score_mnt_val >= 0.45:
        vig_label, vig_color = "VIGILANCE", "#d97706"
    else:
        vig_label, vig_color = "MODÉRÉ", "#059669"

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #003366 0%, #0b4f8c 55%, #1d5fa7 100%);
                color: white; padding: 1.5rem 2rem; border-radius: 12px; margin-bottom: 0.4rem;">
        <div style="font-size:0.75rem; letter-spacing:0.1em; opacity:0.85; font-weight:700;">
            OBSERVATOIRE CLIMAT & MALADIES NON TRANSMISSIBLES · RÉPUBLIQUE DÉMOCRATIQUE DU CONGO
        </div>
        <h2 style="margin:0.35rem 0 0.4rem 0; color:white; font-size:1.85rem; font-weight:800;">
            Climat et MNT en RDC : anticiper plutôt que subir
        </h2>
        <div style="font-size:0.93rem; opacity:0.92; max-width:900px;">
            Fardeau thermique, facteurs de risque, stress cardiovasculaire et rénal, vulnérabilité respiratoire et risques croisés
            pour les 26 provinces ({prov_sel} · Scénario {scen_choice} · Horizon 2026–2040).
        </div>
        <div style="display:flex; height:5px; width:100%; margin-top:1.1rem; border-radius:3px; overflow:hidden;">
            <div style="flex:1; background:#007FFF;"></div>
            <div style="flex:0.35; background:#F7D618;"></div>
            <div style="flex:1; background:#CE1021;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background: linear-gradient(120deg, #0f172a 0%, #1e3a5f 60%, #785a10 100%);
                padding: 1.3rem 1.5rem; border-radius: 12px; margin: 0.8rem 0 1.2rem 0; color: white;">
        <div style="font-size:1.35rem; font-weight:800; margin-bottom:0.25rem;">
            Anticiper, c'est soigner avant.
        </div>
        <div style="font-size:0.88rem; opacity:0.88; margin-bottom:1rem;">
            La chaleur et les poussières/fumées frappent le cœur, les vaisseaux, les reins et les poumons :
            les organes mêmes des maladies non transmissibles. Ces données montrent où et quand agir.
        </div>
        <div style="display:grid; grid-template-columns: repeat(5, 1fr); gap:10px;">
            <div style="background:rgba(255,255,255,0.09); border:1px solid rgba(255,255,255,0.18); border-radius:8px; padding:10px;">
                <span style="background:#facc15; color:#0f172a; font-weight:800; border-radius:50%; padding:2px 7px; font-size:0.75rem;">1</span>
                <div style="font-weight:700; margin-top:6px;">Climat</div>
                <div style="font-size:0.76rem; opacity:0.82;">Chaleur, sécheresse, extrêmes P95</div>
            </div>
            <div style="background:rgba(255,255,255,0.09); border:1px solid rgba(255,255,255,0.18); border-radius:8px; padding:10px;">
                <span style="background:#facc15; color:#0f172a; font-weight:800; border-radius:50%; padding:2px 7px; font-size:0.75rem;">2</span>
                <div style="font-weight:700; margin-top:6px;">Exposition</div>
                <div style="font-size:0.76rem; opacity:0.82;">26 provinces, urbain & rural</div>
            </div>
            <div style="background:rgba(255,255,255,0.09); border:1px solid rgba(255,255,255,0.18); border-radius:8px; padding:10px;">
                <span style="background:#facc15; color:#0f172a; font-weight:800; border-radius:50%; padding:2px 7px; font-size:0.75rem;">3</span>
                <div style="font-weight:700; margin-top:6px;">Organes</div>
                <div style="font-size:0.76rem; opacity:0.82;">Cœur, vaisseaux, reins, poumons</div>
            </div>
            <div style="background:rgba(255,255,255,0.09); border:1px solid rgba(255,255,255,0.18); border-radius:8px; padding:10px;">
                <span style="background:#facc15; color:#0f172a; font-weight:800; border-radius:50%; padding:2px 7px; font-size:0.75rem;">4</span>
                <div style="font-weight:700; margin-top:6px;">Patients MNT</div>
                <div style="font-size:0.76rem; opacity:0.82;">Hypertension, diabète, BPCO, AVC</div>
            </div>
            <div style="background:rgba(255,255,255,0.09); border:1px solid rgba(255,255,255,0.18); border-radius:8px; padding:10px;">
                <span style="background:#facc15; color:#0f172a; font-weight:800; border-radius:50%; padding:2px 7px; font-size:0.75rem;">5</span>
                <div style="font-weight:700; margin-top:6px;">Action</div>
                <div style="font-size:0.76rem; opacity:0.82;">Alerte, conseil, suivi adapté</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    sub_mnt = st.radio(
        "EXPLORER L'OBSERVATOIRE CLIMAT & MNT :",
        [
            "Vue d'ensemble",
            "Fardeau & Classement",
            "Chaleur & Cardio-Rénal",
            "Qualité de l'air & Respiratoire",
            "Risques croisés",
            "Outils & Alertes"
        ],
        horizontal=True
    )
    st.markdown("---")

    if sub_mnt == "Vue d'ensemble":
        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(f"""<div class="kpi-card"><div class="kpi-label">Score Vulnérabilité Climat–MNT</div>
            <div class="kpi-val">{score_mnt_val:.2f} / 1.0</div>
            <div class="kpi-sub">Indice composite thermique & sec</div></div>""", unsafe_allow_html=True)
        k2.markdown(f"""<div class="kpi-card"><div class="kpi-label">Niveau de Vigilance Chaleur</div>
            <div class="kpi-val" style="color:{vig_color};">{vig_label}</div>
            <div class="kpi-sub">Risque AVC, hypertension & rénal</div></div>""", unsafe_allow_html=True)
        k3.markdown(f"""<div class="kpi-card"><div class="kpi-label">Indice de Chaleur Ressentie (Est.)</div>
            <div class="kpi-val">{mnt_cur['Indice_Chaleur_Estime']:.1f} °C</div>
            <div class="kpi-sub">Tmax normale : {norm_sub['Temp_Max_C']:.1f} °C</div></div>""", unsafe_allow_html=True)
        k4.markdown(f"""<div class="kpi-card"><div class="kpi-label">Surcharge Thermique 2040 ({scen_choice})</div>
            <div class="kpi-val" style="color:#dc2626;">+{delta_t_mnt:.2f} °C</div>
            <div class="kpi-sub">Tendance : {norm_sub['Sen_Temp']:+.2f} °C/déc.</div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns([1.05, 1.15])
        with c1:
            st.markdown("**Cartographie de la vulnérabilité Climat–MNT (26 provinces)**")
            fig_m_map = px.choropleth_map(
                df_mnt, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
                color="Score_MNT", color_continuous_scale="OrRd", range_color=[0.2, 0.85],
                map_style="carto-positron", zoom=3.6, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
            )
            fig_m_map.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=470)
            st.plotly_chart(fig_m_map, use_container_width=True)
        with c2:
            st.markdown("**Profil sanitaire comparé : Climat & MNT (Radar multi-aléas)**")
            categories = ["Cardio-Rénal", "Respiratoire", "Inondations/Hydrique", "Stress Thermique", "Sécheresse"]
            vals_sel = [
                mnt_cur["Risque_Cardio_Renal"], mnt_cur["Risque_Respiratoire"],
                mnt_cur["Risque_Hydrique_Inond"], mnt_cur["Score_Thermique"], mnt_cur["Score_Secheresse"]
            ]
            vals_nat = [
                df_mnt["Risque_Cardio_Renal"].mean(), df_mnt["Risque_Respiratoire"].mean(),
                df_mnt["Risque_Hydrique_Inond"].mean(), df_mnt["Score_Thermique"].mean(), df_mnt["Score_Secheresse"].mean()
            ]
            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(r=vals_sel + [vals_sel[0]], theta=categories + [categories[0]], fill='toself', name=prov_sel, line_color="#dc2626"))
            fig_radar.add_trace(go.Scatterpolar(r=vals_nat + [vals_nat[0]], theta=categories + [categories[0]], fill='toself', name="Moyenne RDC", line_color="#1d5fa7"))
            fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), height=470, margin={"r":30,"t":30,"l":30,"b":20})
            st.plotly_chart(fig_radar, use_container_width=True)

    elif sub_mnt == "Fardeau & Classement":
        st.markdown("**Double fardeau sanitaire : composantes Cardio-Rénale et Respiratoire par province**")
        df_mnt_s = df_mnt.sort_values("Score_MNT", ascending=True)
        fig_b = go.Figure()
        fig_b.add_trace(go.Bar(y=df_mnt_s["Province"], x=df_mnt_s["Risque_Cardio_Renal"], name="Stress thermique (Cardio-Rénal)", orientation="h", marker_color="#dc2626"))
        fig_b.add_trace(go.Bar(y=df_mnt_s["Province"], x=df_mnt_s["Risque_Respiratoire"], name="Sécheresse & poussières (Respiratoire)", orientation="h", marker_color="#d97706"))
        fig_b.update_layout(barmode="stack", height=560, margin={"r":10,"t":10,"l":10,"b":20}, xaxis_title="Score combiné", legend=dict(orientation="h", y=1.02))
        st.plotly_chart(fig_b, use_container_width=True)

        st.markdown("**Top 10 des provinces prioritaires pour la prévention Climat–MNT**")
        top10 = df_mnt.sort_values("Score_MNT", ascending=False).head(10)[
            ["Province", "Temp_Max_C", "Sen_Temp", "Risque_Cardio_Renal", "Risque_Respiratoire", "Score_MNT"]
        ].reset_index(drop=True)
        st.dataframe(top10, use_container_width=True)

        st.markdown("**Carte du fardeau global Climat–MNT (Score combiné par province)**")
        fig_map_fardeau = px.choropleth_map(
            df_mnt, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Score_MNT", color_continuous_scale="YlOrRd", range_color=[0.2, 0.85],
            hover_data=["Risque_Cardio_Renal", "Risque_Respiratoire", "Niveau_Alerte"],
            map_style="carto-positron", zoom=3.8, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
        )
        fig_map_fardeau.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=480)
        st.plotly_chart(fig_map_fardeau, use_container_width=True)

    elif sub_mnt == "Chaleur & Cardio-Rénal":
        st.markdown(f"**Trajectoire prospective d'exposition thermique et stress cardio-rénal (2026–2040) — {prov_sel}**")
        base_t = norm_sub["Temp_Moy_C"]
        fig_cp = go.Figure()
        fig_cp.add_trace(go.Scatter(x=proj_245["Annee"], y=((proj_245["Temp_Proj_C"] - base_t) * 15) + 100, name="CMIP6 SSP2-4.5 (modéré)", line=dict(color="#059669", width=3)))
        fig_cp.add_trace(go.Scatter(x=proj_585["Annee"], y=((proj_585["Temp_Proj_C"] - base_t) * 15) + 100, name="CMIP6 SSP5-8.5 (critique)", line=dict(color="#dc2626", width=3, dash="dot")))
        fig_cp.add_hline(y=100, line_dash="dash", line_color="#64748b", annotation_text="Référence 1991–2020 (Base 100)")
        fig_cp.update_layout(height=380, yaxis_title="Indice de stress thermique (Base 100)")
        st.plotly_chart(fig_cp, use_container_width=True)

        st.markdown("**Évolution historique des températures moyennes (1981–2024)**")
        fig_hm = go.Figure()
        fig_hm.add_trace(go.Scatter(x=hist_sub["Annee"], y=hist_sub["Temp_Moy_C"], mode="lines+markers", line=dict(color="#dc2626", width=2.5), name="Température moyenne (°C)"))
        fig_hm.add_hline(y=norm_sub["Temp_Moy_C"], line_dash="dash", line_color="#0f172a", annotation_text="Normale 1991–2020")
        fig_hm.update_layout(height=340)
        st.plotly_chart(fig_hm, use_container_width=True)

        st.markdown("**Carte du risque thermique Cardio-Rénal (26 provinces)**")
        fig_map_cardio = px.choropleth_map(
            df_mnt, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Risque_Cardio_Renal", color_continuous_scale="Reds", range_color=[0.1, 0.95],
            hover_data=["Temp_Max_C", "Indice_Chaleur_Estime", "Sen_Temp"],
            map_style="carto-positron", zoom=3.8, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
        )
        fig_map_cardio.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=480)
        st.plotly_chart(fig_map_cardio, use_container_width=True)

    elif sub_mnt == "Qualité de l'air & Respiratoire":
        st.markdown("**Proxy climatique de vulnérabilité respiratoire (Déficit hydrique, poussières & feux de brousse)**")
        fig_resp = px.scatter(
            df_mnt, x="Precip_mm", y="Temp_Max_C", size="Risque_Respiratoire",
            color="Score_MNT", hover_name="Province", color_continuous_scale="OrRd",
            labels={"Precip_mm": "Pluie annuelle normale (mm)", "Temp_Max_C": "Température max. (°C)"},
            title="Identification des foyers chauds et secs (risque asthme / BPCO / fumées)"
        )
        fig_resp.update_layout(height=460)
        st.plotly_chart(fig_resp, use_container_width=True)

        st.markdown("**Carte de la vulnérabilité respiratoire (Sécheresse, poussières & feux)**")
        fig_map_resp = px.choropleth_map(
            df_mnt, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Risque_Respiratoire", color_continuous_scale="YlOrBr", range_color=[0.1, 0.95],
            hover_data=["Precip_mm", "Temp_Max_C"],
            map_style="carto-positron", zoom=3.8, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
        )
        fig_map_resp.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=480)
        st.plotly_chart(fig_map_resp, use_container_width=True)

    elif sub_mnt == "Risques croisés":
        st.markdown("**Matrice des risques croisés : Maladies Infectieuses (Inondations) vs MNT (Chaleur/Sécheresse)**")
        fig_cross = px.scatter(
            df_mnt, x="Risque_Hydrique_Inond", y="Score_MNT", text="Province",
            size="Score_Composite", color="Score_MNT", color_continuous_scale="Turbo",
            labels={"Risque_Hydrique_Inond": "Risque hydrique & inondations (Choléra)", "Score_MNT": "Risque Climat–MNT (Cardio-Rénal & Respiratoire)"},
            title="Double fardeau sanitaire : croisement Infectieux × MNT (26 provinces)"
        )
        fig_cross.update_traces(textposition="top center")
        fig_cross.update_layout(height=520)
        st.plotly_chart(fig_cross, use_container_width=True)

        st.markdown("**Carte du double fardeau sanitaire croisé (Infectieux × MNT)**")
        fig_map_cross = px.choropleth_map(
            df_mnt, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Score_Risque_Croise", color_continuous_scale="Turbo", range_color=[0.2, 0.85],
            hover_data=["Risque_Hydrique_Inond", "Score_MNT", "Niveau_Alerte"],
            map_style="carto-positron", zoom=3.8, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
        )
        fig_map_cross.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=480)
        st.plotly_chart(fig_map_cross, use_container_width=True)

    elif sub_mnt == "Outils & Alertes":
        st.markdown(f"**Bulletin d'alerte sanitaire et recommandations préventives — {prov_sel}**")
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            st.info(f"""
            **Recommandations pour les structures de santé ({vig_label}) :**
            - **Patients hypertendus / cardiaques :** Adapter la surveillance tensionnelle lors des pics > 34 °C et renforcer la prévention de la déshydratation.
            - **Patients rénaux / diabétiques :** Suivi accru de la fonction rénale et de l'équilibre hydrique en période chaude et sèche.
            - **Patients asthmatiques / BPCO :** Prévention lors des épisodes de poussières et de feux de brousse saisonniers.
            """)
        with col_a2:
            csv_mnt = df_mnt[[
                "Province", "Temp_Moy_C", "Temp_Max_C", "Sen_Temp",
                "Risque_Cardio_Renal", "Risque_Respiratoire",
                "Risque_Hydrique_Inond", "Score_MNT", "Score_Risque_Croise", "Niveau_Alerte"
            ]].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
            st.download_button(
                label="📥 Télécharger la base complète Climat & MNT (CSV)",
                data=csv_mnt,
                file_name="Atlas_RDC_Climat_MNT_26_Provinces.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.markdown("**Carte des niveaux d'alerte sanitaire par province (Climat–MNT)**")
        fig_map_alerte = px.choropleth_map(
            df_mnt, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Niveau_Alerte",
            color_discrete_map={"CRITIQUE": "#dc2626", "VIGILANCE": "#d97706", "MODÉRÉ": "#059669"},
            category_orders={"Niveau_Alerte": ["CRITIQUE", "VIGILANCE", "MODÉRÉ"]},
            hover_data=["Score_MNT", "Indice_Chaleur_Estime"],
            map_style="carto-positron", zoom=3.8, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
        )
        fig_map_alerte.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=480)
        st.plotly_chart(fig_map_alerte, use_container_width=True)

# ==============================================================================
# ONGLET 8 : RISQUE D'INSÉCURITÉ ALIMENTAIRE & CHANGEMENT CLIMATIQUE
# ==============================================================================
with tabs[7]:
    df_food = df_atlas.copy()
    df_food["Stress_Hydrique_Agri"] = (
        0.65 * df_food["Score_Secheresse"] + 0.35 * (1 - df_food["Precip_mm"].rank(pct=True))
    )
    df_food["Choc_Thermique_Agri"] = (
        0.60 * df_food["Score_Thermique"] + 0.40 * df_food["Sen_Temp"].rank(pct=True)
    )
    df_food["Destruction_Recoltes_Inond"] = df_food["Score_Inondation"]
    df_food["Score_Insecurite_Alim"] = (
        0.40 * df_food["Stress_Hydrique_Agri"]
        + 0.35 * df_food["Choc_Thermique_Agri"]
        + 0.25 * df_food["Destruction_Recoltes_Inond"]
    )
    df_food["Statut_Agri"] = df_food["Score_Insecurite_Alim"].apply(
        lambda x: "CRITIQUE" if x >= 0.65 else ("VULNÉRABLE" if x >= 0.45 else "MODÉRÉ")
    )

    if prov_sel == "Ensemble de la RDC":
        food_cur = df_food.mean(numeric_only=True)
    else:
        food_cur = df_food[df_food["Province"] == prov_sel].iloc[0]

    score_food_val = food_cur["Score_Insecurite_Alim"]
    if score_food_val >= 0.65:
        f_label, f_color = "CRITIQUE", "#dc2626"
    elif score_food_val >= 0.45:
        f_label, f_color = "VULNÉRABLE", "#d97706"
    else:
        f_label, f_color = "MODÉRÉ", "#059669"

    delta_p_food = ((proj_sub["Precip_Proj_mm"].mean() - norm_sub["Precip_mm"]) / norm_sub["Precip_mm"]) * 100
    delta_t_food = proj_sub["Temp_Proj_C"].iloc[-1] - norm_sub["Temp_Moy_C"]

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #14532d 0%, #166534 55%, #0f766e 100%);
                color: white; padding: 1.5rem 2rem; border-radius: 12px; margin-bottom: 0.6rem;">
        <div style="font-size:0.75rem; letter-spacing:0.1em; opacity:0.85; font-weight:700;">
            SÉCURITÉ ALIMENTAIRE & RÉSILIENCE AGRICOLE · RÉPUBLIQUE DÉMOCRATIQUE DU CONGO
        </div>
        <h2 style="margin:0.35rem 0 0.4rem 0; color:white; font-size:1.85rem; font-weight:800;">
            Risque climatique et insécurité alimentaire en RDC
        </h2>
        <div style="font-size:0.93rem; opacity:0.92; max-width:900px;">
            Exposition des cultures vivrières (manioc, maïs, riz, haricot) au stress hydrique, aux chocs thermiques
            et aux inondations destructrices ({prov_sel} · Scénario {scen_choice} · Horizon 2026–2040).
        </div>
    </div>
    """, unsafe_allow_html=True)

    fk1, fk2, fk3, fk4 = st.columns(4)
    fk1.markdown(f"""<div class="kpi-card"><div class="kpi-label">Score Risque Insécurité Alimentaire</div>
        <div class="kpi-val">{score_food_val:.2f} / 1.0</div>
        <div class="kpi-sub">Indice composite agro-climatique</div></div>""", unsafe_allow_html=True)
    fk2.markdown(f"""<div class="kpi-card"><div class="kpi-label">Niveau de Vulnérabilité</div>
        <div class="kpi-val" style="color:{f_color};">{f_label}</div>
        <div class="kpi-sub">Pression sur les rendements vivriers</div></div>""", unsafe_allow_html=True)
    fk3.markdown(f"""<div class="kpi-card"><div class="kpi-label">Évolution Pluie 2026–2040</div>
        <div class="kpi-val" style="color:#1d5fa7;">{delta_p_food:+.1f}%</div>
        <div class="kpi-sub">vs normale 1991–2020 ({scen_choice})</div></div>""", unsafe_allow_html=True)
    fk4.markdown(f"""<div class="kpi-card"><div class="kpi-label">Surcharge Thermique Cultures (2040)</div>
        <div class="kpi-val" style="color:#dc2626;">+{delta_t_food:.2f} °C</div>
        <div class="kpi-sub">Tmax normale : {norm_sub['Temp_Max_C']:.1f} °C</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    cf1, cf2 = st.columns([1.05, 1.15])
    with cf1:
        st.markdown("**Carte du risque d'insécurité alimentaire climatique (26 provinces)**")
        fig_food_map = px.choropleth_map(
            df_food, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
            color="Score_Insecurite_Alim", color_continuous_scale="YlOrRd", range_color=[0.2, 0.85],
            hover_data=["Stress_Hydrique_Agri", "Choc_Thermique_Agri", "Destruction_Recoltes_Inond", "Statut_Agri"],
            map_style="carto-positron", zoom=3.6, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
        )
        fig_food_map.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=490)
        st.plotly_chart(fig_food_map, use_container_width=True)

    with cf2:
        st.markdown("**Les 3 facteurs climatiques pesant sur les récoltes par province**")
        df_food_s = df_food.sort_values("Score_Insecurite_Alim", ascending=True)
        fig_fbar = go.Figure()
        fig_fbar.add_trace(go.Bar(y=df_food_s["Province"], x=df_food_s["Stress_Hydrique_Agri"] * 0.40, name="Stress hydrique / Sécheresse (40%)", orientation="h", marker_color="#d97706"))
        fig_fbar.add_trace(go.Bar(y=df_food_s["Province"], x=df_food_s["Choc_Thermique_Agri"] * 0.35, name="Choc thermique (35%)", orientation="h", marker_color="#dc2626"))
        fig_fbar.add_trace(go.Bar(y=df_food_s["Province"], x=df_food_s["Destruction_Recoltes_Inond"] * 0.25, name="Inondations / Pertes post-récolte (25%)", orientation="h", marker_color="#1d5fa7"))
        fig_fbar.update_layout(
            barmode="stack", height=510, margin={"r":10,"t":10,"l":10,"b":20},
            xaxis_title="Contribution au score d'insécurité alimentaire",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
        )
        st.plotly_chart(fig_fbar, use_container_width=True)

    st.markdown("---")
    st.markdown("### Analyse détaillée des 3 facteurs climatiques pesant sur les récoltes")
    st.caption("Sélectionnez un facteur pour afficher sa carte choroplèthe dédiée, le classement des 26 provinces et son graphique explicatif.")

    f_tabs = st.tabs([
        "1. Stress hydrique / Sécheresse (40%)",
        "2. Choc thermique (35%)",
        "3. Inondations / Pertes post-récolte (25%)"
    ])

    with f_tabs[0]:
        col_s1, col_s2 = st.columns([1.05, 1.15])
        with col_s1:
            st.markdown("**Carte : Stress hydrique / Sécheresse (26 provinces)**")
            fig_map_sec = px.choropleth_map(
                df_food, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
                color="Stress_Hydrique_Agri", color_continuous_scale="YlOrBr", range_color=[0, 1],
                hover_data=["Precip_mm", "Score_Secheresse"],
                map_style="carto-positron", zoom=3.6, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
            )
            fig_map_sec.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=440)
            st.plotly_chart(fig_map_sec, use_container_width=True)

        with col_s2:
            st.markdown("**Top 10 des provinces les plus exposées au stress hydrique**")
            df_sec_top = df_food.sort_values("Stress_Hydrique_Agri", ascending=True).tail(10)
            fig_bar_sec = px.bar(
                df_sec_top, x="Stress_Hydrique_Agri", y="Province", orientation="h",
                color="Stress_Hydrique_Agri", color_continuous_scale="YlOrBr",
                labels={"Stress_Hydrique_Agri": "Indice de stress hydrique (0–1)"}
            )
            fig_bar_sec.update_layout(height=440, margin={"r":10,"t":10,"l":10,"b":20}, coloraxis_showscale=False)
            st.plotly_chart(fig_bar_sec, use_container_width=True)

        st.markdown("**Relation entre pluie annuelle normale (mm) et stress hydrique agricole**")
        fig_scat_sec = px.scatter(
            df_food, x="Precip_mm", y="Stress_Hydrique_Agri", text="Province",
            size="Score_Insecurite_Alim", color="Stress_Hydrique_Agri", color_continuous_scale="YlOrBr",
            labels={"Precip_mm": "Pluie annuelle normale (mm)", "Stress_Hydrique_Agri": "Stress hydrique (0–1)"}
        )
        fig_scat_sec.update_traces(textposition="top center")
        fig_scat_sec.update_layout(height=360)
        st.plotly_chart(fig_scat_sec, use_container_width=True)

    with f_tabs[1]:
        col_t1, col_t2 = st.columns([1.05, 1.15])
        with col_t1:
            st.markdown("**Carte : Choc thermique agricole (26 provinces)**")
            fig_map_th = px.choropleth_map(
                df_food, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
                color="Choc_Thermique_Agri", color_continuous_scale="Reds", range_color=[0, 1],
                hover_data=["Temp_Max_C", "Sen_Temp"],
                map_style="carto-positron", zoom=3.6, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
            )
            fig_map_th.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=440)
            st.plotly_chart(fig_map_th, use_container_width=True)

        with col_t2:
            st.markdown("**Top 10 des provinces les plus exposées au choc thermique**")
            df_th_top = df_food.sort_values("Choc_Thermique_Agri", ascending=True).tail(10)
            fig_bar_th = px.bar(
                df_th_top, x="Choc_Thermique_Agri", y="Province", orientation="h",
                color="Choc_Thermique_Agri", color_continuous_scale="Reds",
                labels={"Choc_Thermique_Agri": "Indice de choc thermique (0–1)"}
            )
            fig_bar_th.update_layout(height=440, margin={"r":10,"t":10,"l":10,"b":20}, coloraxis_showscale=False)
            st.plotly_chart(fig_bar_th, use_container_width=True)

        st.markdown("**Température maximale vs vitesse de réchauffement (pente de Theil-Sen)**")
        fig_scat_th = px.scatter(
            df_food, x="Temp_Max_C", y="Sen_Temp", text="Province",
            size="Choc_Thermique_Agri", color="Choc_Thermique_Agri", color_continuous_scale="Reds",
            labels={"Temp_Max_C": "Température max. normale (°C)", "Sen_Temp": "Tendance Theil-Sen (°C/déc.)"}
        )
        fig_scat_th.update_traces(textposition="top center")
        fig_scat_th.update_layout(height=360)
        st.plotly_chart(fig_scat_th, use_container_width=True)

    with f_tabs[2]:
        col_i1, col_i2 = st.columns([1.05, 1.15])
        with col_i1:
            st.markdown("**Carte : Inondations & pertes post-récolte (26 provinces)**")
            fig_map_in = px.choropleth_map(
                df_food, geojson=geojson, locations="Province", featureidkey="properties.NAME_1",
                color="Destruction_Recoltes_Inond", color_continuous_scale="Blues", range_color=[0, 1],
                hover_data=["Pluie_Extreme_P95", "Score_Inondation"],
                map_style="carto-positron", zoom=3.6, center={"lat": -2.8, "lon": 23.6}, opacity=0.84
            )
            fig_map_in.update_layout(margin={"r":0,"t":10,"l":0,"b":0}, height=440)
            st.plotly_chart(fig_map_in, use_container_width=True)

        with col_i2:
            st.markdown("**Top 10 des provinces les plus exposées aux inondations**")
            df_in_top = df_food.sort_values("Destruction_Recoltes_Inond", ascending=True).tail(10)
            fig_bar_in = px.bar(
                df_in_top, x="Destruction_Recoltes_Inond", y="Province", orientation="h",
                color="Destruction_Recoltes_Inond", color_continuous_scale="Blues",
                labels={"Destruction_Recoltes_Inond": "Indice d'inondation / pertes (0–1)"}
            )
            fig_bar_in.update_layout(height=440, margin={"r":10,"t":10,"l":10,"b":20}, coloraxis_showscale=False)
            st.plotly_chart(fig_bar_in, use_container_width=True)

        st.markdown("**Pluies extrêmes (P95) vs risque de destruction des récoltes**")
        fig_scat_in = px.scatter(
            df_food, x="Pluie_Extreme_P95", y="Destruction_Recoltes_Inond", text="Province",
            size="Score_Insecurite_Alim", color="Destruction_Recoltes_Inond", color_continuous_scale="Blues",
            labels={"Pluie_Extreme_P95": "Pluie extrême P95 (mm/j)", "Destruction_Recoltes_Inond": "Risque inondation (0–1)"}
        )
        fig_scat_in.update_traces(textposition="top center")
        fig_scat_in.update_layout(height=360)
        st.plotly_chart(fig_scat_in, use_container_width=True)

    cm_f1, cm_f2 = st.columns(2)
    with cm_f1:
        st.markdown("**Matrice agro-climatique : Pluviométrie vs Température max.**")
        fig_fscat = px.scatter(
            df_food, x="Precip_mm", y="Temp_Max_C", size="Score_Insecurite_Alim",
            color="Statut_Agri", hover_name="Province",
            color_discrete_map={"CRITIQUE": "#dc2626", "VULNÉRABLE": "#d97706", "MODÉRÉ": "#059669"},
            labels={"Precip_mm": "Pluie annuelle normale (mm)", "Temp_Max_C": "Température max. (°C)"},
            title="Provinces exposées au déficit hydrique et à la chaleur"
        )
        fig_fscat.update_layout(height=420)
        st.plotly_chart(fig_fscat, use_container_width=True)

    with cm_f2:
        st.markdown(f"**Trajectoire du stress agro-climatique (2026–2040) — {prov_sel}**")
        proj_f = proj_sub.copy()
        proj_f["Indice_Pression_Agri"] = (
            (norm_sub["Precip_mm"] / proj_f["Precip_Proj_mm"]) * 50
            + (((proj_f["Temp_Proj_C"] - norm_sub["Temp_Moy_C"]) * 12) + 50)
        )
        fig_fline = go.Figure()
        fig_fline.add_trace(go.Scatter(
            x=proj_f["Annee"], y=proj_f["Indice_Pression_Agri"],
            mode="lines+markers", name=f"Pression agro-climatique ({scen_choice})",
            line=dict(color="#15803d", width=3)
        ))
        fig_fline.add_hline(y=100, line_dash="dash", line_color="#64748b", annotation_text="Référence 1991–2020 (Base 100)")
        fig_fline.update_layout(height=420, yaxis_title="Indice de pression (Base 100)")
        st.plotly_chart(fig_fline, use_container_width=True)

    csv_food = df_food[[
        "Province", "Precip_mm", "Temp_Max_C", "Stress_Hydrique_Agri",
        "Choc_Thermique_Agri", "Destruction_Recoltes_Inond", "Score_Insecurite_Alim", "Statut_Agri"
    ]].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label="📥 Télécharger la base provinciale Sécurité Alimentaire & Climat (CSV)",
        data=csv_food,
        file_name="Atlas_RDC_Securite_Alimentaire_26_Provinces.csv",
        mime="text/csv"
    )

# ==============================================================================
# ONGLET 9 : MÉTÉO EN DIRECT (7–14 JOURS), CARTE ANIMÉE & AGENT IA D'ALERTES
# ==============================================================================
with tabs[8]:
    st.markdown(f"<div class='section-title'>Météo en Direct (7–14 jours) & Agent IA d'Alertes — {prov_sel}</div>", unsafe_allow_html=True)
    st.caption("Prévisions journalières en temps réel via Open-Meteo (mise à jour automatique toutes les 30 min, sans clé API) croisées avec les risques MNT, Sécurité Alimentaire et projections CMIP6 2026–2040.")

    coords_rdc = {
        "Ensemble de la RDC": ("Kinshasa (Réf.)", -4.3276, 15.3136),
        "Bas-Uele": ("Buta", 2.7858, 24.7299),
        "Équateur": ("Mbandaka", 0.0487, 18.2603),
        "Haut-Katanga": ("Lubumbashi", -11.6876, 27.5026),
        "Haut-Lomami": ("Kamina", -8.7351, 24.9979),
        "Haut-Uele": ("Isiro", 2.7739, 27.6160),
        "Ituri": ("Bunia", 1.5594, 30.2522),
        "Kasaï": ("Tshikapa", -6.4162, 20.8000),
        "Kasaï-Central": ("Kananga", -5.8962, 22.4166),
        "Kasaï-Oriental": ("Mbuji-Mayi", -6.1360, 23.5898),
        "Kinshasa": ("Kinshasa", -4.3276, 15.3136),
        "Kongo-Central": ("Matadi", -5.8167, 13.4500),
        "Kwango": ("Kenge", -4.8333, 17.0333),
        "Kwilu": ("Bandundu", -3.3169, 17.3806),
        "Lomami": ("Kabinda", -6.1379, 24.4818),
        "Lualaba": ("Kolwezi", -10.7148, 25.4667),
        "Mai-Ndombe": ("Inongo", -1.9500, 18.2667),
        "Maniema": ("Kindu", -2.9437, 25.9224),
        "Mongala": ("Lisala", 2.1513, 21.5167),
        "Nord-Kivu": ("Goma", -1.6792, 29.2228),
        "Nord-Ubangi": ("Gbadolite", 4.2790, 21.0028),
        "Sankuru": ("Lusambo", -4.9667, 23.4333),
        "Sud-Kivu": ("Bukavu", -2.5083, 28.8608),
        "Sud-Ubangi": ("Gemena", 3.2565, 19.7723),
        "Tanganyika": ("Kalemie", -5.9475, 29.1947),
        "Tshopo": ("Kisangani", 0.5153, 25.1910),
        "Tshuapa": ("Boende", -0.2816, 20.8805),
    }

    ville_ref, lat_m, lon_m = coords_rdc.get(prov_sel, ("Kinshasa", -4.3276, 15.3136))

    @st.cache_data(ttl=1800)
    def fetch_meteo_14j(lat, lon):
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}"
            f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"
            f"&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
            f"&timezone=auto&forecast_days=14"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "AtlasClimatiqueRDC/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    @st.cache_data(ttl=1800)
    def fetch_meteo_26_provinces_14j():
        provs = [p for p in coords_rdc.keys() if p != "Ensemble de la RDC"]
        lats = ",".join(str(coords_rdc[p][1]) for p in provs)
        lons = ",".join(str(coords_rdc[p][2]) for p in provs)
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lats}&longitude={lons}"
            f"&daily=temperature_2m_max,precipitation_sum"
            f"&timezone=auto&forecast_days=14"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "AtlasClimatiqueRDC/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data_list = json.loads(resp.read().decode("utf-8"))
        rows = []
        for prov_name, item in zip(provs, data_list):
            daily = item["daily"]
            for d, tmax, pl in zip(daily["time"], daily["temperature_2m_max"], daily["precipitation_sum"]):
                rows.append({
                    "Province": prov_name,
                    "Date": d,
                    "T_Max": tmax,
                    "Pluie_mm": pl
                })
        return pd.DataFrame(rows)

    meteo_ok = False
    try:
        meteo_data = fetch_meteo_14j(lat_m, lon_m)
        meteo_ok = True
    except Exception:
        st.warning(f"Impossible de joindre l'API Open-Meteo pour {ville_ref} pour le moment.")

    if meteo_ok:
        cur = meteo_data["current"]
        daily = meteo_data["daily"]
        df_14j = pd.DataFrame({
            "Date": daily["time"],
            "T_Max": daily["temperature_2m_max"],
            "T_Min": daily["temperature_2m_min"],
            "Pluie_mm": daily["precipitation_sum"],
            "Prob_Pluie_Pct": daily["precipitation_probability_max"]
        })

        horizon_m = st.radio("HORIZON DE PRÉVISION POUR LES COURBES & ALERTES :", ["7 prochains jours", "14 prochains jours"], horizontal=True)
        df_m_view = df_14j.head(7) if "7" in horizon_m else df_14j

        mk1, mk2, mk3, mk4 = st.columns(4)
        mk1.markdown(f"""<div class="kpi-card"><div class="kpi-label">Température actuelle ({ville_ref})</div>
            <div class="kpi-val">{cur['temperature_2m']:.1f} °C</div>
            <div class="kpi-sub">Max prévu ({horizon_m}) : {df_m_view['T_Max'].max():.1f} °C</div></div>""", unsafe_allow_html=True)
        mk2.markdown(f"""<div class="kpi-card"><div class="kpi-label">Humidité relative</div>
            <div class="kpi-val">{cur['relative_humidity_2m']} %</div>
            <div class="kpi-sub">Vent : {cur['wind_speed_10m']} km/h</div></div>""", unsafe_allow_html=True)
        mk3.markdown(f"""<div class="kpi-card"><div class="kpi-label">Cumul pluie ({horizon_m})</div>
            <div class="kpi-val" style="color:#1d5fa7;">{df_m_view['Pluie_mm'].sum():.1f} mm</div>
            <div class="kpi-sub">Pic journalier : {df_m_view['Pluie_mm'].max():.1f} mm</div></div>""", unsafe_allow_html=True)

        tmax_peak = df_m_view["T_Max"].max()
        rain_peak = df_m_view["Pluie_mm"].max()
        if tmax_peak >= 35 or rain_peak >= 35:
            al_lbl, al_col = "ALERTE ROUGE", "#dc2626"
        elif tmax_peak >= 32 or rain_peak >= 20:
            al_lbl, al_col = "VIGILANCE", "#d97706"
        else:
            al_lbl, al_col = "NORMAL", "#059669"

        mk4.markdown(f"""<div class="kpi-card"><div class="kpi-label">Alerte Météo ({horizon_m})</div>
            <div class="kpi-val" style="color:{al_col};">{al_lbl}</div>
            <div class="kpi-sub">Seuil : ≥35°C ou ≥35 mm/j</div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        cm1, cm2 = st.columns(2)
        with cm1:
            fig_tm = go.Figure()
            fig_tm.add_trace(go.Scatter(x=df_m_view["Date"], y=df_m_view["T_Max"], mode="lines+markers", name="Temp. Max (°C)", line=dict(color="#dc2626", width=3)))
            fig_tm.add_trace(go.Scatter(x=df_m_view["Date"], y=df_m_view["T_Min"], mode="lines+markers", name="Temp. Min (°C)", line=dict(color="#1d5fa7", width=2.5)))
            fig_tm.add_hline(y=34, line_dash="dash", line_color="#ea580c", annotation_text="Seuil stress thermique (34°C)")
            fig_tm.update_layout(title=f"Prévisions de température ({horizon_m}) — {ville_ref}", height=360)
            st.plotly_chart(fig_tm, use_container_width=True)
        with cm2:
            fig_pr = go.Figure()
            fig_pr.add_trace(go.Bar(x=df_m_view["Date"], y=df_m_view["Pluie_mm"], name="Pluie prévue (mm)", marker_color="#1d5fa7"))
            fig_pr.add_hline(y=25, line_dash="dash", line_color="#dc2626", annotation_text="Seuil pluie intense (25 mm/j)")
            fig_pr.update_layout(title=f"Prévisions de précipitations ({horizon_m}) — {ville_ref}", height=360, yaxis_title="mm / jour")
            st.plotly_chart(fig_pr, use_container_width=True)

        st.markdown("---")
        st.markdown("### 🗺️ Carte animée des prévisions météo (26 provinces · 7 à 14 jours)")
        st.caption("Appuyez sur le bouton ▶ (Play) en bas de la carte ou déplacez le curseur pour suivre l'évolution jour par jour.")

        var_anim = st.radio(
            "PARAMÈTRE À ANIMER SUR LA CARTE :",
            ["Température maximale (°C)", "Précipitations journalières (mm)"],
            horizontal=True
        )

        try:
            df_anim_all = fetch_meteo_26_provinces_14j()
            if "7" in horizon_m:
                dates_keep = sorted(df_anim_all["Date"].unique())[:7]
                df_anim_plot = df_anim_all[df_anim_all["Date"].isin(dates_keep)].copy()
            else:
                df_anim_plot = df_anim_all.copy()

            if "Température" in var_anim:
                col_anim, scale_anim, r_anim = "T_Max", "RdYlBu_r", [20, 38]
            else:
                col_anim, scale_anim, r_anim = "Pluie_mm", "Blues", [0, 40]

            fig_anim = px.choropleth_map(
                df_anim_plot,
                geojson=geojson,
                locations="Province",
                featureidkey="properties.NAME_1",
                color=col_anim,
                animation_frame="Date",
                color_continuous_scale=scale_anim,
                range_color=r_anim,
                hover_data=["T_Max", "Pluie_mm"],
                map_style="carto-positron",
                zoom=3.7,
                center={"lat": -2.8, "lon": 23.6},
                opacity=0.84
            )
            fig_anim.update_layout(margin={"r":0, "t":10, "l":0, "b":0}, height=540)
            st.plotly_chart(fig_anim, use_container_width=True)
        except Exception:
            st.warning("La carte animée des 26 provinces n'a pas pu être chargée temporairement (API Open-Meteo occupée).")

        st.markdown("### 🤖 Agent IA Climatique — Bulletin d'alerte & Recommandations")
        recommandations = []
        if tmax_peak >= 34:
            recommandations.append(f"🔥 **Alerte Chaleur ({tmax_peak:.1f} °C prévu) :** Risque élevé de stress thermique (hypertension, AVC, déshydratation rénale). Conseiller l'hydratation, éviter l'effort entre 11h et 16h et protéger les cultures sensibles.")
        elif tmax_peak >= 31:
            recommandations.append(f"🌡️ **Vigilance Chaleur ({tmax_peak:.1f} °C) :** Surveillance recommandée pour les personnes âgées et patients atteints de MNT.")
        else:
            recommandations.append(f"✅ **Confort thermique ({tmax_peak:.1f} °C max) :** Pas de vague de chaleur extrême attendue sur la période.")

        if rain_peak >= 30:
            recommandations.append(f"🌧️ **Alerte Pluie Intense ({rain_peak:.1f} mm/j) :** Risque de ruissellement, crues localisées, érosion des sols agricoles et pics de maladies hydriques (choléra).")
        elif rain_peak >= 15:
            recommandations.append(f"🌦️ **Pluies modérées à soutenues ({rain_peak:.1f} mm/j) :** Favorables aux semis, mais surveiller le drainage dans les zones basses.")
        else:
            recommandations.append(f"☀️ **Séquence sèche ({df_m_view['Pluie_mm'].sum():.1f} mm sur la période) :** Surveiller l'humidité des sols et les risques de poussières / feux de brousse.")

        delta_t_2040_ia = proj_sub["Temp_Proj_C"].iloc[-1] - norm_sub["Temp_Moy_C"]
        st.info(
            f"**Synthèse IA pour {prov_sel} ({ville_ref}) — Horizon ({horizon_m}) & Long terme (2040)**\n\n"
            + "\n\n".join(recommandations)
            + f"\n\n📈 **Perspective 2026–2040 ({scen_choice}) :** Selon les modèles NASA NEX-GDDP-CMIP6, "
            f"la température moyenne de **{prov_sel}** devrait augmenter de **+{delta_t_2040_ia:.2f} °C** d'ici 2040 "
            f"par rapport à la normale 1991–2020, ce qui augmentera la fréquence de ces épisodes de vigilance."
        )

        csv_14j = df_m_view.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label=f"📥 Télécharger les prévisions météo ({horizon_m} — {ville_ref}) (CSV)",
            data=csv_14j,
            file_name=f"Meteo_{ville_ref.replace(' ', '_')}.csv",
            mime="text/csv"
        )

    st.markdown("""<div class="method-note">
    ℹ️ <b>Note scientifique :</b> La météo journalière précise est fiable à un horizon de <b>7 à 14 jours</b> (API Open-Meteo, mise à jour automatique toutes les 30 min). 
    À l'horizon <b>2026–2040</b>, aucune IA ne peut prédire le temps exact d'un jour donné : les projections CMIP6 fournies par cet atlas 
    indiquent les <b>tendances, anomalies saisonnières et probabilités de jours extrêmes</b>.
    </div>""", unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
<div style="display:flex; justify-content:space-between; align-items:center; color:#475569; font-size:0.88rem; padding-bottom:1.5rem;">
    <div>
        <b style="color:#0f172a; font-size:1rem;">Ir. MSc Stephin Mbokolo Mbaka</b><br>
        Modélisation Appliquée en Santé Globale, Changement Climatique & Sciences de l'Environnement · RDC<br>
        <i>Source : CHIRPS v2.0 & ERA5-Land (1981–2024), Normale OMM (1991–2020), Projections NASA NEX-GDDP-CMIP6 (2026–2040), Météo Open-Meteo.</i>
    </div>
</div>
""", unsafe_allow_html=True)

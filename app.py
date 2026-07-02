import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

# --- Configuration Supabase ---
# En local : remplace directement les valeurs ci-dessous.
# Sur Streamlit Cloud : mets ces valeurs dans "Secrets" (voir README) et utilise st.secrets.
SUPABASE_URL = "https://bjycrhowutxrzysoufjl.supabase.co"
SUPABASE_KEY = "sb_publishable_ZV8qUhNhx4rZrCv-ls0Usw_gPkoICyL"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Suivi de dépenses", page_icon="💰", layout="wide")
st.title("Suivi de dépenses personnelles")

# --- Chargement des données ---
@st.cache_data(ttl=60)
def charger_donnees():
    reponse = supabase.table("depenses").select("*").execute()
    df = pd.DataFrame(reponse.data)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["mois"] = df["date"].dt.to_period("M").astype(str)
    return df

df = charger_donnees()

if df.empty:
    st.warning("Aucune donnée trouvée. Lance d'abord generate_data.py pour insérer des dépenses de test.")
    st.stop()

# --- Filtres ---
col_f1, col_f2 = st.columns(2)
with col_f1:
    categories_choisies = st.multiselect(
        "Filtrer par catégorie", options=sorted(df["categorie"].unique()),
        default=sorted(df["categorie"].unique())
    )
df_filtre = df[df["categorie"].isin(categories_choisies)]

# --- Indicateurs clés ---
col1, col2, col3 = st.columns(3)
col1.metric("Total dépensé", f"{df_filtre['montant'].sum():,.0f} FCFA")
col2.metric("Nombre de dépenses", len(df_filtre))
col3.metric("Dépense moyenne", f"{df_filtre['montant'].mean():,.0f} FCFA")

st.divider()

# --- Graphiques ---
col_g1, col_g2 = st.columns(2)

with col_g1:
    st.subheader("Répartition par catégorie")
    fig_camembert = px.pie(
        df_filtre, names="categorie", values="montant", hole=0.4
    )
    st.plotly_chart(fig_camembert, use_container_width=True)

with col_g2:
    st.subheader("Évolution mensuelle")
    df_mensuel = df_filtre.groupby("mois")["montant"].sum().reset_index()
    fig_evolution = px.line(
        df_mensuel, x="mois", y="montant", markers=True
    )
    fig_evolution.update_layout(xaxis_title="Mois", yaxis_title="Montant (FCFA)")
    st.plotly_chart(fig_evolution, use_container_width=True)

st.divider()
st.subheader("Détail des dépenses")
st.dataframe(
    df_filtre[["date", "categorie", "description", "montant"]].sort_values("date", ascending=False),
    use_container_width=True
)

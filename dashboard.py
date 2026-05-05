import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from collections import Counter
import re

DB_URL = "postgresql+psycopg://fashion:fashion@localhost:5433/fashion_dw?sslmode=disable"

st.set_page_config(
    page_title="Fashion Trends Dashboard",
    page_icon="👗",
    layout="wide"
)

st.title("👗 Fashion Trends Pipeline - Dashboard")
st.markdown("---")

@st.cache_data(ttl=300)
def load_data():
    engine = create_engine(DB_URL)
    with engine.connect() as conn:
        df = pd.read_sql("SELECT * FROM articles ORDER BY inserted_at DESC", conn)
    return df

try:
    df = load_data()

    # ── KPIs ──────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Articles", len(df))
    col2.metric("Sources", df["source"].nunique())
    col3.metric("Langues", df["language"].nunique())
    col4.metric("Categories", df["category"].nunique())

    st.markdown("---")

    # ── Row 1 ─────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📰 Articles par Source")
        source_counts = df["source"].value_counts().reset_index()
        source_counts.columns = ["source", "count"]
        fig = px.bar(source_counts, x="source", y="count",
                     color="source", title="Nombre d'articles par source")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🌍 Articles par Langue")
        lang_counts = df["language"].value_counts().reset_index()
        lang_counts.columns = ["language", "count"]
        fig = px.pie(lang_counts, values="count", names="language",
                     title="Distribution par langue")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ── Row 2 ─────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📅 Articles par Jour")
        df["date"] = pd.to_datetime(df["date"])
        daily = df.groupby("date").size().reset_index(name="count")
        fig = px.line(daily, x="date", y="count",
                      title="Evolution du nombre d articles par jour")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🏷️ Articles par Catégorie")
        cat_counts = df["category"].value_counts().head(10).reset_index()
        cat_counts.columns = ["category", "count"]
        fig = px.bar(cat_counts, x="count", y="category",
                     orientation="h", title="Top 10 categories")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ── Mots clés ─────────────────────────────────────────
    st.subheader("🔑 Mots Clés les Plus Fréquents")
    STOPWORDS = {"the","a","an","and","or","but","in","on","at","to","for",
                 "of","with","by","from","is","was","are","were","be","been",
                 "have","has","had","do","does","did","will","would","could",
                 "should","may","might","this","that","these","those","it",
                 "its","as","into","about","up","out","can","we","our","their"}

    all_words = []
    for content in df["content"].dropna():
        words = re.findall(r'\b[a-zA-Z]{4,}\b', content.lower())
        all_words.extend([w for w in words if w not in STOPWORDS])

    word_freq = Counter(all_words).most_common(20)
    word_df = pd.DataFrame(word_freq, columns=["mot", "frequence"])
    fig = px.bar(word_df, x="frequence", y="mot", orientation="h",
                 color="frequence", title="Top 20 mots clés fashion")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ── Table articles récents ─────────────────────────────
    st.subheader("📋 Derniers Articles Collectés")
    st.dataframe(
        df[["title","source","category","language","date"]].head(20),
        use_container_width=True
    )

except Exception as e:
    st.error(f"Erreur connexion base de données : {e}")
    st.info("Vérifiez que PostgreSQL est démarré et que la pipeline a été exécutée.")
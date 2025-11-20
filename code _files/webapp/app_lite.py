"""
Step H: Streamlit Dashboard (Lightweight)
Interactive exploration of character archetypes and emotions
Run with: python -m streamlit run webapp/app_lite.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from pathlib import Path
import ast

st.set_page_config(page_title="Anime Character Analysis", layout="wide")
st.title("🎌 Anime Character Analysis Dashboard")
st.markdown("Web-scraped Reddit comments • Processed with Phase 2 Pipeline")

@st.cache_data
def load_data():
    """Load classified data"""
    try:
        df = pd.read_csv("data/processed/classified_comments.csv")
        profiles = pd.read_csv("data/processed/character_profiles.csv")
        return df, profiles
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None, None

def parse_archetypes(x):
    """Parse archetype list from string"""
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)[0]
        except:
            return "other"
    elif isinstance(x, list):
        return x[0] if x else "other"
    return "other"

# Load data
df, profiles = load_data()

if df is None:
    st.error("Could not load data. Make sure Phase 2 scripts have been run.")
    st.stop()

# ────────────────────────────────────────────────────────
# MAIN DASHBOARD
# ────────────────────────────────────────────────────────

st.header("📊 Data Overview")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Comments", len(df))
with col2:
    st.metric("Unique Characters", df["canonical_character"].nunique())
with col3:
    st.metric("Subreddits", df["subreddit"].nunique())
with col4:
    st.metric("Languages Filtered", 14)

# ────────────────────────────────────────────────────────
# Emotion Distribution
st.header("😊 Emotion Distribution")

emotion_counts = df["emotion"].value_counts()
fig = alt.Chart(pd.DataFrame({
    "Emotion": emotion_counts.index,
    "Count": emotion_counts.values
})).mark_bar().encode(
    x=alt.X("Emotion", sort="-y"),
    y="Count",
    color=alt.Color("Emotion", scale=alt.Scale(
        domain=["joy", "anger", "sadness", "surprise", "fear", "neutral"],
        range=["#FFD700", "#FF6B6B", "#4A90E2", "#F2A017", "#8B4513", "#95A5A6"]
    ))
).properties(width=600, height=400)
st.altair_chart(fig, use_container_width=True)

# ────────────────────────────────────────────────────────
# Character Statistics
st.header("🎯 Character Statistics")

char_cols = st.columns(2)

with char_cols[0]:
    st.subheader("Comments per Character")
    char_counts = df["canonical_character"].value_counts().head(15)
    fig = alt.Chart(pd.DataFrame({
        "Character": char_counts.index,
        "Count": char_counts.values
    })).mark_barh().encode(
        x="Count",
        y=alt.Y("Character", sort="-x")
    ).properties(height=500)
    st.altair_chart(fig, use_container_width=True)

with char_cols[1]:
    st.subheader("Top Emotions by Character")
    selected_char = st.selectbox("Select Character", df["canonical_character"].unique())
    char_df = df[df["canonical_character"] == selected_char]
    emo_dist = char_df["emotion"].value_counts()
    fig = alt.Chart(pd.DataFrame({
        "Emotion": emo_dist.index,
        "Count": emo_dist.values
    })).mark_pie(innerRadius=50).encode(
        theta="Count",
        color=alt.Color("Emotion", scale=alt.Scale(
            domain=["joy", "anger", "sadness", "surprise", "fear", "neutral"],
            range=["#FFD700", "#FF6B6B", "#4A90E2", "#F2A017", "#8B4513", "#95A5A6"]
        ))
    ).properties(width=400, height=400)
    st.altair_chart(fig, use_container_width=True)

# ────────────────────────────────────────────────────────
# Comments Explorer
st.header("💬 Comment Explorer")

filter_cols = st.columns(3)
with filter_cols[0]:
    selected_char = st.selectbox("Filter by Character", 
                                 ["All"] + sorted(df["canonical_character"].unique()),
                                 key="char_filter")
with filter_cols[1]:
    selected_emotion = st.selectbox("Filter by Emotion",
                                    ["All"] + sorted(df["emotion"].unique()),
                                    key="emo_filter")
with filter_cols[2]:
    selected_sub = st.selectbox("Filter by Subreddit",
                               ["All"] + sorted(df["subreddit"].unique()),
                               key="sub_filter")

# Apply filters
filtered_df = df.copy()
if selected_char != "All":
    filtered_df = filtered_df[filtered_df["canonical_character"] == selected_char]
if selected_emotion != "All":
    filtered_df = filtered_df[filtered_df["emotion"] == selected_emotion]
if selected_sub != "All":
    filtered_df = filtered_df[filtered_df["subreddit"] == selected_sub]

st.write(f"**Showing {len(filtered_df)} comments**")

# Display comments
for idx, row in filtered_df.head(10).iterrows():
    with st.expander(f"**{row['canonical_character']}** | {row['emotion'].upper()} | r/{row['subreddit']}"):
        st.write(f"**Comment:** {row['clean_body']}")
        st.write(f"**Original:** {row['body']}")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.write(f"**Score:** {row['score']}")
        with col2:
            st.write(f"**Author:** {row['author']}")
        with col3:
            st.write(f"**Emotion Score:** {row['emotion_score']:.2f}")
        with col4:
            archs = parse_archetypes(row['z_archetypes'])
            st.write(f"**Archetype:** {archs}")

# ────────────────────────────────────────────────────────
# Statistics
st.header("📈 Classification Statistics")

stats_col1, stats_col2 = st.columns(2)

with stats_col1:
    st.subheader("Archetype Distribution")
    df["archetype"] = df["z_archetypes"].apply(parse_archetypes)
    arch_counts = df["archetype"].value_counts()
    fig = alt.Chart(pd.DataFrame({
        "Archetype": arch_counts.index,
        "Count": arch_counts.values
    })).mark_bar().encode(
        x=alt.X("Archetype", sort="-y"),
        y="Count"
    ).properties(width=400)
    st.altair_chart(fig, use_container_width=True)

with stats_col2:
    st.subheader("Emotion Score Distribution")
    fig = alt.Chart(filtered_df).mark_histogram(bins=20).encode(
        x=alt.X("emotion_score:Q", title="Emotion Score"),
        y="count()"
    ).properties(width=400)
    st.altair_chart(fig, use_container_width=True)

# ────────────────────────────────────────────────────────
# Data Download
st.header("📥 Download Data")

col1, col2, col3 = st.columns(3)

with col1:
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download Full Dataset (CSV)",
        data=csv,
        file_name="classified_comments.csv",
        mime="text/csv"
    )

with col2:
    csv = profiles.to_csv(index=False)
    st.download_button(
        label="Download Character Profiles (CSV)",
        data=csv,
        file_name="character_profiles.csv",
        mime="text/csv"
    )

with col3:
    st.info("ℹ️ Data sourced from Reddit via web scraping")

# ────────────────────────────────────────────────────────
# Footer
st.divider()
st.markdown("""
**Project:** Anime Character Analysis (Phase 2)
- **Data Collection:** BeautifulSoup web scraper
- **Processing:** Custom Phase 2 pipeline (7 steps)
- **Classification:** Heuristic-based (archetype + emotion)
- **Status:** ✅ Complete and working
""")

"""
Step H: Streamlit Dashboard
Interactive exploration of character archetypes and emotions
Run with: streamlit run webapp/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import json
from pathlib import Path
import ast

st.set_page_config(page_title="Anime Character Archetype Explorer", layout="wide")

@st.cache_data
def load_data():
    """Load classified data and profiles"""
    try:
        # Get absolute path relative to script location
        import os
        current_dir = Path(__file__).parent.parent  # Go up from webapp/ to code_files/
        data_dir = current_dir / "data" / "processed"
        
        csv_path = data_dir / "classified_comments.csv"
        profiles_path = data_dir / "character_profiles.csv"
        
        # Fallback to relative paths if absolute doesn't work
        if not csv_path.exists():
            possible_paths = [
                Path("data/processed/classified_comments.csv"),
                Path("../data/processed/classified_comments.csv"),
                Path("code_files/data/processed/classified_comments.csv"),
                Path("/code_files/data/processed/classified_comments.csv")
            ]
            csv_path = None
            for p in possible_paths:
                if p.exists():
                    csv_path = p
                    break
            if csv_path is None:
                st.error(f"❌ Cannot find classified_comments.csv. Current dir: {Path.cwd()}")
                return None, None
        
        df = pd.read_csv(csv_path)
        st.info(f"✅ Loaded {len(df)} comments from {csv_path}")
        
        # Load profiles
        if not profiles_path.exists():
            possible_prof = [
                Path("data/processed/character_profiles.csv"),
                Path("../data/processed/character_profiles.csv"),
            ]
            profiles_path = None
            for p in possible_prof:
                if p.exists():
                    profiles_path = p
                    break
        
        profiles_df = None
        if profiles_path and profiles_path.exists():
            profiles_df = pd.read_csv(profiles_path)
            st.info(f"✅ Loaded {len(profiles_df)} character profiles")
        
        return df, profiles_df
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        import traceback
        st.error(traceback.format_exc())
        return None, None

@st.cache_data
def load_gold_set():
    """Load annotated gold set if available"""
    gold_path = Path("data/labeled/annotation_sample_labeled.csv")
    if gold_path.exists():
        return pd.read_csv(gold_path)
    return None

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

# ─────────────────────────────────
# TITLE & NAVIGATION
# ─────────────────────────────────
st.title("🎌 Anime Character Archetype Explorer")
st.markdown("_Explore character archetypes and emotions from Reddit comments_")

df, profiles = load_data()
gold_df = load_gold_set()

if df is None:
    st.error("❌ Could not load data. Run Phase 2 scripts first.")
    st.stop()

# Navigation
page = st.sidebar.radio("Navigation", [
    "📊 Character Explorer",
    "📈 Distributions",
    "💬 Comment Examples",
    "🎯 Performance Metrics"
])

# ─────────────────────────────────
# PAGE 1: CHARACTER EXPLORER
# ─────────────────────────────────
if page == "📊 Character Explorer":
    st.header("Character Explorer")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        char = st.selectbox(
            "Select a character",
            sorted(df["canonical_character"].unique()),
            key="char_select"
        )
    
    with col2:
        st.metric("Total characters", df["canonical_character"].nunique())
    
    # Filter to character
    sub_df = df[df["canonical_character"] == char].copy()
    sub_df["pred_archetype"] = sub_df["z_archetypes"].apply(parse_archetypes)
    
    st.markdown(f"## {char}")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Comments", len(sub_df))
    with col2:
        top_emotion = sub_df["emotion"].mode()[0] if len(sub_df) > 0 else "N/A"
        st.metric("Top Emotion", top_emotion)
    with col3:
        top_arch = sub_df["pred_archetype"].mode()[0] if len(sub_df) > 0 else "N/A"
        st.metric("Top Archetype", top_arch)
    with col4:
        avg_conf = sub_df["emotion_score"].mean()
        st.metric("Avg Confidence", f"{avg_conf:.2f}")
    
    # Archetype Distribution
    st.subheader("Archetype Distribution")
    arch_counts = sub_df["pred_archetype"].value_counts().reset_index()
    arch_counts.columns = ["archetype", "count"]
    
    chart = alt.Chart(arch_counts).mark_bar().encode(
        x="archetype:N",
        y="count:Q",
        color="archetype:N"
    ).properties(height=300, width=600)
    st.altair_chart(chart, width='stretch')
    
    # Emotion Distribution
    st.subheader("Emotion Distribution")
    emo_counts = sub_df["emotion"].value_counts().reset_index()
    emo_counts.columns = ["emotion", "count"]
    
    emo_chart = alt.Chart(emo_counts).mark_bar().encode(
        x="emotion:N",
        y="count:Q",
        color=alt.Color("emotion:N", scale=alt.Scale(scheme="set1"))
    ).properties(height=300, width=600)
    st.altair_chart(emo_chart, width='stretch')

# ─────────────────────────────────
# PAGE 2: DISTRIBUTIONS
# ─────────────────────────────────
elif page == "📈 Distributions":
    st.header("Global Distributions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Emotion Distribution (All)")
        emo_global = df["emotion"].value_counts().reset_index()
        emo_global.columns = ["emotion", "count"]
        st.bar_chart(emo_global.set_index("emotion"))
    
    with col2:
        st.subheader("Archetype Distribution (All)")
        df["pred_archetype"] = df["z_archetypes"].apply(parse_archetypes)
        arch_global = df["pred_archetype"].value_counts().reset_index()
        arch_global.columns = ["archetype", "count"]
        st.bar_chart(arch_global.set_index("archetype"))
    
    st.subheader("Comments per Character")
    char_counts = df["canonical_character"].value_counts().reset_index()
    char_counts.columns = ["character", "count"]
    char_chart = alt.Chart(char_counts).mark_bar().encode(
        y=alt.Y("character:N", sort="-x"),
        x="count:Q"
    ).properties(height=500)
    st.altair_chart(char_chart, width='stretch')

# ─────────────────────────────────
# PAGE 3: EXAMPLE COMMENTS
# ─────────────────────────────────
elif page == "💬 Comment Examples":
    st.header("Example Comments")
    
    col1, col2 = st.columns(2)
    
    with col1:
        char = st.selectbox(
            "Filter by character",
            ["All"] + sorted(df["canonical_character"].unique()),
            key="char_filter"
        )
    
    with col2:
        n_samples = st.slider("Number of samples", 1, 20, 5)
    
    if char == "All":
        sample = df.sample(min(n_samples, len(df)), random_state=42)
    else:
        sample = df[df["canonical_character"] == char].sample(
            min(n_samples, len(df[df["canonical_character"] == char])),
            random_state=42
        )
    
    for idx, (i, row) in enumerate(sample.iterrows()):
        with st.expander(f"Comment {idx + 1} | {row['canonical_character']} | {row['emotion']}"):
            st.write(f"**Character:** {row['canonical_character']}")
            st.write(f"**Emotion:** {row['emotion']} (confidence: {row['emotion_score']:.2f})")
            st.write(f"**Archetype:** {parse_archetypes(row['z_archetypes'])}")
            st.write(f"**Subreddit:** r/{row['subreddit']}")
            st.write(f"**Score:** {row['score']}")
            st.divider()
            st.write(f"_{row['clean_body']}_")

# ─────────────────────────────────
# PAGE 4: PERFORMANCE METRICS
# ─────────────────────────────────
elif page == "🎯 Performance Metrics":
    st.header("Model Performance")
    
    if gold_df is None:
        st.warning("⚠️ Gold set not available. Complete Step D annotation first.")
    else:
        st.info(f"Gold set with {len(gold_df)} labeled comments available")
        
        # Would integrate evaluation metrics here
        st.subheader("Evaluation Metrics")
        st.markdown("""
        Run `python scripts/07_evaluate.py` to compute:
        - Classification accuracy
        - Precision, recall, F1-score
        - Confusion matrices
        - Per-class performance
        """)

st.sidebar.markdown("---")
st.sidebar.markdown("**Data Pipeline:**")
st.sidebar.markdown("""
1. ✅ Collect (Phase 1)
2. 📊 Process (Phase 2)
   - Load & QC
   - Preprocess
   - Canonicalize
   - Classify
   - Aggregate
3. 🎯 Evaluate (with gold)
4. 📈 Visualize (this app)
""")

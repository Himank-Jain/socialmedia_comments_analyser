"""
Step E: Archetype classification + emotion detection
Uses heuristic-based classification to avoid heavy transformer dependencies
"""

import pandas as pd
from pathlib import Path
import re
from tqdm import tqdm

# Paths
IN = Path("data/processed/preprocessed_canonical.csv")
OUT = Path("data/processed/classified_comments.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

# Archetype keywords
ARCHETYPE_KEYWORDS = {
    "tsundere": ["tsundere", "cold", "rude", "tsun", "hide feelings", "secretly like"],
    "yandere": ["yandere", "obsessed", "devoted", "yan", "crazy in love", "violent love"],
    "kuudere": ["kuudere", "emotionless", "calm", "cold exterior", "cool", "stoic", "stoicism"],
    "dandere": ["dandere", "shy", "quiet", "soft-spoken", "reserved", "timid", "withdrawn"],
    "genki": ["genki", "energetic", "enthusiastic", "hyperactive", "cheerful", "bubbly", "energetic"],
    "bishounen": ["handsome", "beautiful", "pretty boy", "attractive", "hot", "gorgeous", "cool looking"],
    "bishoujo": ["cute", "pretty", "beautiful", "gorgeous", "stunning", "hot", "attractive"],
}

# Emotion keywords
EMOTION_KEYWORDS = {
    "joy": ["love", "amazing", "great", "awesome", "best", "cool", "fun", "happy", "good", "favourite", "favorite"],
    "anger": ["hate", "terrible", "awful", "worst", "bad", "annoying", "angry", "furious", "rude"],
    "sadness": ["sad", "tragic", "death", "poor", "unfortunate", "depressed", "crying", "hurt", "painful"],
    "surprise": ["wow", "shocked", "surprising", "unexpected", "amazing", "crazy", "insane", "unbelievable"],
    "fear": ["scary", "afraid", "worried", "nervous", "anxious", "frightened", "terrified"],
    "neutral": ["think", "believe", "character", "series", "anime", "show", "episode", "interesting"],
}

def classify_archetype(text):
    """Classify archetype based on keywords"""
    text_lower = text.lower()
    matches = {}
    
    for archetype, keywords in ARCHETYPE_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        if count > 0:
            matches[archetype] = count
    
    if matches:
        max_count = max(matches.values())
        result = [k for k, v in matches.items() if v == max_count]
    else:
        result = ["other"]
    
    # Create score dict
    scores = {arch: matches.get(arch, 0) / 5 for arch in ARCHETYPE_KEYWORDS.keys()}
    scores["other"] = 0 if result != ["other"] else 1.0
    
    return result, scores

def classify_emotion(text):
    """Classify emotion based on keywords"""
    text_lower = text.lower()
    matches = {}
    
    for emotion, keywords in EMOTION_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        matches[emotion] = count
    
    if max(matches.values()) > 0:
        top_emotion = max(matches, key=matches.get)
        score = matches[top_emotion] / 5
    else:
        top_emotion = "neutral"
        score = 0.5
    
    return top_emotion, score

def main():
    print(f"\n{'='*60}")
    print("STEP E: CLASSIFICATION (Archetypes + Emotions)")
    print(f"{'='*60}")
    
    print(f"\n1️⃣  Loading data...")
    df = pd.read_csv(IN)
    print(f"   Loaded {len(df)} rows")
    
    print(f"\n2️⃣  Classifying {len(df)} comments...")
    
    archetypes_list = []
    archetype_scores_list = []
    emotions_list = []
    emotion_scores_list = []
    
    for text in tqdm(df["clean_body"].astype(str).tolist(), desc="Classifying"):
        archs, arch_scores = classify_archetype(text)
        archetypes_list.append(archs)
        archetype_scores_list.append(arch_scores)
        
        emo, emo_score = classify_emotion(text)
        emotions_list.append(emo)
        emotion_scores_list.append(emo_score)
    
    df["z_archetypes"] = archetypes_list
    df["z_archetype_scores"] = archetype_scores_list
    df["emotion"] = emotions_list
    df["emotion_score"] = emotion_scores_list
    
    print(f"\n3️⃣  Saving to {OUT}...")
    df.to_csv(OUT, index=False)
    print(f"   ✅ Saved {len(df)} classified comments")
    
    print(f"\n4️⃣  Statistics:")
    print(f"   Emotion distribution:")
    for emo, count in df["emotion"].value_counts().items():
        print(f"      {emo:15} → {count:4} ({100*count/len(df):.1f}%)")
    
    print(f"\n{'='*60}")
    print("✅ CLASSIFICATION COMPLETE")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()

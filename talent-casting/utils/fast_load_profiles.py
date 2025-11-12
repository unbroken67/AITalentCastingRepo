#!/usr/bin/env python3
"""
Quick batch profile loader - loads existing profile JSONs into ChromaDB with new embeddings
This is much faster than regenerating profiles from scratch
"""

import json
import os
import sys
from tqdm import tqdm

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.chroma_client import chroma_client
from agent.utils.llm_client import llm_client

def create_profile_text(profile):
    """Create searchable text from profile for embedding"""
    text_parts = [
        profile.get("name", "Unknown"),
        f"Age {profile.get('demographics', {}).get('age', 'N/A')}",
        profile.get('demographics', {}).get('gender', 'Unknown'),
        profile.get('demographics', {}).get('ethnicity', 'Unknown'),
        f"{profile.get('experience', {}).get('years', 0)} years experience",
        f"Skills: {', '.join(profile.get('skills', []))}",
        f"Genres: {', '.join(profile.get('experience', {}).get('genres', []))}",
        f"Build: {profile.get('physical_attributes', {}).get('build', 'average')}",
    ]
    
    # Handle distinctive_features which might not exist in all profiles
    features = profile.get('physical_attributes', {}).get('distinctive_features', [])
    if features:
        text_parts.append(f"Features: {', '.join(features)}")
    
    return " | ".join(text_parts)

def load_profiles_batch(json_file, batch_size=10):
    """Load profiles from JSON and add to ChromaDB in batches"""
    print(f"\n📂 Loading profiles from: {json_file}")
    
    with open(json_file, 'r') as f:
        profiles = json.load(f)
    
    print(f"   Found {len(profiles)} profiles")
    
    embeddings_client = llm_client.get_embeddings()
    
    # Process in batches
    for i in range(0, len(profiles), batch_size):
        batch = profiles[i:i+batch_size]
        batch_texts = [create_profile_text(p) for p in batch]
        
        print(f"   Generating embeddings for batch {i//batch_size + 1}/{(len(profiles)-1)//batch_size + 1}...", end="\r")
        
        # Generate all embeddings in one API call
        batch_embeddings = embeddings_client.embed_documents(batch_texts)
        
        # Prepare batch data
        talent_ids = [p['id'] for p in batch]
        metadatas = [{'profile_json': json.dumps(p)} for p in batch]
        
        # Add to ChromaDB
        chroma_client.add_talent_profiles_batch(
            talent_ids=talent_ids,
            embeddings=batch_embeddings,
            metadatas=metadatas
        )
    
    print(f"   ✅ Loaded {len(profiles)} profiles")
    return len(profiles)

def main():
    """Load all existing profile JSONs into ChromaDB"""
    print("=" * 70)
    print("FAST PROFILE LOADER - Using Existing JSONs")
    print("=" * 70)
    
    data_dir = "data/talent_profiles"
    profile_files = [
        f"{data_dir}/profiles.json",                              # 75 synthetic
        f"{data_dir}/cornell_profiles_standardized.json",         # 200 Cornell (standardized)
        f"{data_dir}/imdb_profiles_standardized.json"             # 500 IMDb (standardized)
    ]
    
    total_loaded = 0
    
    for json_file in profile_files:
        if os.path.exists(json_file):
            count = load_profiles_batch(json_file, batch_size=10)
            total_loaded += count
        else:
            print(f"⚠️  File not found: {json_file}")
    
    # Verify
    collection = chroma_client.get_or_create_talent_collection()
    final_count = collection.count()
    
    print("\n" + "=" * 70)
    print("LOADING COMPLETE")
    print("=" * 70)
    print(f"✅ Total profiles in ChromaDB: {final_count}")
    print(f"✅ Embedding model: gemini-embedding-001 (384 dimensions)")
    print(f"\n🚀 System ready for talent matching!")

if __name__ == "__main__":
    main()

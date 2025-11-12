#!/usr/bin/env python3
"""
Reload all 775 talent profiles with multi-vector embeddings
Separates skills, demographics, physical, and experience into different embedding vectors
"""

import json
import os
import sys
from tqdm import tqdm

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.chroma_client import chroma_client
from agent.utils.llm_client import llm_client

def create_multivector_embeddings(profile):
    """
    Create separate embeddings for different feature categories
    
    Returns:
        Dict with keys: 'skills', 'demographics', 'physical', 'experience'
    """
    embeddings_client = llm_client.get_embeddings()
    
    # 1. Skills embedding (40% weight) - NO NAME
    skills = profile.get('skills', [])
    skills_text = f"Skills: {', '.join(skills)}"
    
    # Add personality traits to skills if available (from distinctive features)
    features = profile.get('physical_attributes', {}).get('distinctive_features', [])
    personality_features = [f for f in features if f not in ['eyes', 'hair', 'height', 'build']]
    if personality_features:
        skills_text += f" | Traits: {', '.join(personality_features)}"
    
    # 2. Demographics embedding (20% weight) - NO NAME
    demo = profile.get('demographics', {})
    demo_text = f"Age {demo.get('age', 'N/A')} | {demo.get('gender', 'Unknown')} | {demo.get('ethnicity', 'Unknown')}"
    
    # 3. Physical attributes embedding (20% weight) - NO NAME
    phys = profile.get('physical_attributes', {})
    physical_features = [f for f in features if f in ['eyes', 'hair', 'tall', 'short', 'athletic', 'slim', 'muscular']]
    physical_text = f"Build: {phys.get('build', 'average')} | Height: {phys.get('height', 'average')}"
    if physical_features:
        physical_text += f" | Features: {', '.join(physical_features)}"
    
    # 4. Experience embedding (20% weight) - NO NAME
    exp = profile.get('experience', {})
    genres = exp.get('genres', [])
    years = exp.get('years', 0)
    experience_text = f"{years} years experience | Genres: {', '.join(genres)}"
    
    # Add notable roles if available
    notable_roles = exp.get('notable_roles', [])
    if notable_roles:
        # Just count and mention, don't list names
        experience_text += f" | {len(notable_roles)} notable productions"
    
    # Generate all embeddings in batch for efficiency
    texts = [skills_text, demo_text, physical_text, experience_text]
    embeddings = embeddings_client.embed_documents(texts)
    
    return {
        'skills': embeddings[0],
        'demographics': embeddings[1],
        'physical': embeddings[2],
        'experience': embeddings[3]
    }

def create_structured_metadata(profile):
    """
    Create structured metadata for filtering
    
    Returns:
        Dict with structured fields + profile_json
    """
    demo = profile.get('demographics', {})
    
    return {
        'profile_json': json.dumps(profile),
        'age': demo.get('age', 0),
        'gender': demo.get('gender', 'unknown').lower(),
        'ethnicity': demo.get('ethnicity', 'unknown'),
        'years_experience': profile.get('experience', {}).get('years', 0)
    }

def load_profiles_multivector(json_file, batch_size=20):
    """Load profiles with multi-vector embeddings"""
    print(f"\n📂 Loading profiles from: {json_file}")
    
    with open(json_file, 'r') as f:
        profiles = json.load(f)
    
    print(f"   Found {len(profiles)} profiles")
    print(f"   Generating 4 embeddings per profile (skills, demographics, physical, experience)")
    print(f"   Batch size: {batch_size} profiles = {batch_size * 4} embeddings per batch")
    
    total_profiles = len(profiles)
    num_batches = (total_profiles - 1) // batch_size + 1
    
    import time
    start_time = time.time()
    
    # Process in batches
    for i in range(0, len(profiles), batch_size):
        batch = profiles[i:i+batch_size]
        batch_num = i // batch_size + 1
        
        batch_start = time.time()
        print(f"\n   📦 Batch {batch_num}/{num_batches} ({len(batch)} profiles)...")
        
        # Generate embeddings for each profile
        batch_embeddings = []
        batch_metadatas = []
        batch_ids = []
        
        for idx, profile in enumerate(batch, 1):
            try:
                print(f"      {idx}/{len(batch)}: {profile.get('name', 'Unknown')}...", end='\r')
                
                # Generate multi-vector embeddings
                embeddings = create_multivector_embeddings(profile)
                metadata = create_structured_metadata(profile)
                
                batch_embeddings.append(embeddings)
                batch_metadatas.append(metadata)
                batch_ids.append(profile['id'])
            except Exception as e:
                print(f"\n      ⚠️  Error processing {profile.get('name', 'Unknown')}: {e}")
                continue
        
        # Add batch to ChromaDB
        if batch_embeddings:
            chroma_client.add_talent_profiles_multivector_batch(
                talent_ids=batch_ids,
                embeddings_list=batch_embeddings,
                metadatas=batch_metadatas
            )
            
            batch_time = time.time() - batch_start
            elapsed = time.time() - start_time
            avg_per_batch = elapsed / batch_num
            remaining_batches = num_batches - batch_num
            eta_seconds = remaining_batches * avg_per_batch
            eta_minutes = eta_seconds / 60
            
            print(f"\n      ✅ Added {len(batch_ids)} profiles in {batch_time:.1f}s")
            print(f"      ⏱️  Progress: {batch_num}/{num_batches} batches | Elapsed: {elapsed/60:.1f}m | ETA: {eta_minutes:.1f}m")
    
    total_time = time.time() - start_time
    print(f"\n   ✅ Loaded {len(profiles)} profiles with multi-vector embeddings in {total_time/60:.1f} minutes")
    return len(profiles)

def verify_collections():
    """Verify that all collections have data"""
    print("\n" + "=" * 70)
    print("VERIFYING COLLECTIONS")
    print("=" * 70)
    
    skills_coll = chroma_client.get_or_create_skills_collection()
    demo_coll = chroma_client.get_or_create_demographics_collection()
    physical_coll = chroma_client.get_or_create_physical_collection()
    exp_coll = chroma_client.get_or_create_experience_collection()
    
    print(f"Skills collection: {skills_coll.count()} profiles")
    print(f"Demographics collection: {demo_coll.count()} profiles")
    print(f"Physical collection: {physical_coll.count()} profiles")
    print(f"Experience collection: {exp_coll.count()} profiles")
    
    # Test a search with hard filters
    print("\n🧪 Testing multi-vector search with hard filters...")
    from agent.utils.llm_client import llm_client
    
    embeddings_client = llm_client.get_embeddings()
    test_embeddings = {
        'skills': embeddings_client.embed_query("Skills: martial arts, acting"),
        'demographics': embeddings_client.embed_query("Age 30 | Female | Open"),
        'physical': embeddings_client.embed_query("Build: athletic"),
        'experience': embeddings_client.embed_query("10 years experience | Genres: action")
    }
    
    results = chroma_client.search_talent_multivector(
        role_embeddings=test_embeddings,
        n_results=10,
        age_range=(25, 40),
        gender="female"
    )
    
    print(f"✅ Test search returned {len(results)} candidates")
    if results:
        print(f"   Top candidate: {json.loads(results[0]['metadata']['profile_json']).get('name')}")
        print(f"   Score: {results[0]['total_score']:.3f}")
        print(f"   Category scores: {results[0]['scores']}")

def main():
    """Reload all profiles with multi-vector embeddings"""
    print("=" * 70)
    print("MULTI-VECTOR EMBEDDINGS LOADER")
    print("=" * 70)
    print("This will create 4 separate collections:")
    print("  1. talent_skills (skills + personality traits)")
    print("  2. talent_demographics (age, gender, ethnicity)")
    print("  3. talent_physical (build, height, features)")
    print("  4. talent_experience (years, genres, notable work)")
    print("=" * 70)
    print("\n⚠️  NOTE: This will take 25-40 minutes (3,100 API calls to OpenAI)")
    print("   You can monitor progress or run in background with:")
    print("   nohup python utils/reload_multivector_embeddings.py > reload.log 2>&1 &")
    print("=" * 70)
    
    import time
    overall_start = time.time()
    
    data_dir = "data/talent_profiles"
    profile_files = [
        (f"{data_dir}/profiles.json", "Synthetic profiles", 75),
        (f"{data_dir}/cornell_profiles_standardized.json", "Cornell Dialog profiles", 200),
        (f"{data_dir}/imdb_profiles_standardized.json", "IMDB profiles", 500)
    ]
    
    total_loaded = 0
    
    for json_file, description, expected_count in profile_files:
        if os.path.exists(json_file):
            print(f"\n{'='*70}")
            print(f"📁 Processing: {description} (expected: {expected_count})")
            print(f"{'='*70}")
            count = load_profiles_multivector(json_file, batch_size=20)  # Larger batches
            total_loaded += count
        else:
            print(f"⚠️  File not found: {json_file}")
    
    # Verify
    verify_collections()
    
    overall_time = time.time() - overall_start
    
    print("\n" + "=" * 70)
    print("LOADING COMPLETE")
    print("=" * 70)
    print(f"Total profiles loaded: {total_loaded}")
    print(f"Total embeddings generated: {total_loaded * 4}")
    print(f"Total time: {overall_time/60:.1f} minutes")
    print("\n✅ Multi-vector embeddings ready for matching!")
    print("   - Age and gender hard filters enabled")
    print("   - Feature weights: Skills (40%), Demographics (20%), Physical (20%), Experience (20%)")

if __name__ == "__main__":
    main()

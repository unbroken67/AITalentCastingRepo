#!/usr/bin/env python3
"""
Process IMDb datasets to generate realistic talent profiles
Creates actor profiles from IMDb name.basics and title.principals
"""

import os
import sys
import json
import random
from pathlib import Path
from typing import Dict, List, Set
from collections import defaultdict
from dotenv import load_dotenv
import pandas as pd

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.chroma_client import chroma_client
from openai import OpenAI

# LLM Gateway configuration
LLM_GATEWAY_URL = os.getenv("LLM_GATEWAY_URL", "http://localhost:4000")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")

if not LLM_API_KEY:
    raise ValueError("LLM_API_KEY not found. Please set it in your .env file.")

client = OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_GATEWAY_URL
)

# IMDb dataset path
IMDB_DIR = Path("data/external/imdb")

# Diverse attributes
ETHNICITIES = [
    "Caucasian", "African American", "Asian", "Hispanic/Latino",
    "Middle Eastern", "Native American", "Pacific Islander", 
    "South Asian", "Mixed Race", "Other"
]

SKILLS = [
    "acting", "singing", "dancing", "martial arts", "comedy", "drama",
    "improvisation", "stage combat", "voice acting", "acrobatics",
    "piano", "guitar", "violin", "drumming", "horse riding",
    "swimming", "gymnastics", "parkour", "sign language", "languages",
    "stunts", "fencing", "archery", "yoga", "meditation", "dialects"
]

def load_imdb_actors(max_actors: int = 1000):
    """Load and filter IMDb actors data"""
    print(f"📖 Loading IMDb actor data (targeting {max_actors} actors)...")
    
    actors_file = IMDB_DIR / "name.basics.tsv"
    titles_file = IMDB_DIR / "title.basics.tsv"
    principals_file = IMDB_DIR / "title.principals.tsv"
    
    if not actors_file.exists():
        raise FileNotFoundError(f"IMDb data not found at {actors_file}. Run download_datasets.py --imdb first.")
    
    # Load actors - this is a large file, so we'll process in chunks
    print("  Loading name.basics.tsv...")
    
    # Read in chunks to manage memory
    chunk_size = 100000
    actors_list = []
    
    for chunk in pd.read_csv(actors_file, sep='\t', chunksize=chunk_size, 
                             na_values='\\N', low_memory=False):
        # Filter for actors/actresses only
        actor_chunk = chunk[
            chunk['primaryProfession'].notna() & 
            chunk['primaryProfession'].str.contains('actor|actress', case=False, na=False)
        ]
        
        # Filter out those without birth year (quality filter)
        actor_chunk = actor_chunk[actor_chunk['birthYear'].notna()]
        
        # Only keep those with known titles
        actor_chunk = actor_chunk[actor_chunk['knownForTitles'].notna()]
        
        actors_list.append(actor_chunk)
        
        # Stop when we have enough
        if sum(len(df) for df in actors_list) >= max_actors * 2:
            break
    
    actors_df = pd.concat(actors_list, ignore_index=True)
    
    # Sample if we have too many
    if len(actors_df) > max_actors:
        actors_df = actors_df.sample(n=max_actors, random_state=42)
    
    print(f"  ✅ Loaded {len(actors_df)} actors")
    
    return actors_df

def create_profile_from_imdb(actor_row: pd.Series, actor_id: int) -> Dict:
    """Create a talent profile from IMDb actor data"""
    
    # Calculate current age
    birth_year = int(actor_row['birthYear']) if pd.notna(actor_row['birthYear']) else None
    current_year = 2025
    
    if birth_year:
        age = current_year - birth_year
        # Filter out unrealistic ages
        if age < 18 or age > 90:
            age = random.randint(25, 60)
    else:
        age = random.randint(25, 60)
    
    # Calculate experience (assume started at 18-25)
    start_age = random.randint(18, 25)
    experience_years = max(age - start_age, 0)
    
    # Extract professions
    professions = str(actor_row['primaryProfession']).split(',') if pd.notna(actor_row['primaryProfession']) else ['actor']
    
    # Determine gender from profession (rough heuristic)
    if 'actress' in professions:
        gender = 'Female'
    elif 'actor' in professions:
        gender = random.choice(['Male', 'Male', 'Female'])  # Weighted toward male (historical IMDb bias)
    else:
        gender = random.choice(['Male', 'Female', 'Non-binary'])
    
    # Select skills based on professions
    base_skills = ['acting']
    if 'director' in professions:
        base_skills.append('direction')
    if 'writer' in professions:
        base_skills.append('writing')
    if 'producer' in professions:
        base_skills.append('producing')
    
    # Add random skills
    num_extra_skills = random.randint(3, 7)
    extra_skills = random.sample([s for s in SKILLS if s not in base_skills], 
                                 min(num_extra_skills, len(SKILLS) - len(base_skills)))
    skills = base_skills + extra_skills
    
    # Extract known titles
    known_titles = str(actor_row['knownForTitles']).split(',') if pd.notna(actor_row['knownForTitles']) else []
    num_credits = len(known_titles) + random.randint(5, 30)
    
    # Create notable work string (use first 3 titles as identifiers)
    notable_work = ', '.join([f"Title-{title}" for title in known_titles[:3]])
    
    # Generate personality traits based on number of credits (experienced actors are more versatile)
    if num_credits > 20:
        personality = random.sample(['versatile', 'experienced', 'charismatic', 'professional', 
                                    'dedicated', 'method actor', 'character actor'], 4)
    else:
        personality = random.sample(['emerging', 'dynamic', 'passionate', 'fresh', 
                                    'adaptable', 'energetic'], 3)
    
    profile = {
        'id': f'imdb_{actor_id:05d}',
        'name': str(actor_row['primaryName']),
        'demographics': {
            'age': age,
            'gender': gender,
            'ethnicity': random.choice(ETHNICITIES),
            'height_cm': random.randint(155, 195),
        },
        'skills': skills,
        'experience': {
            'years': experience_years,
            'notable_work': notable_work,
            'genres': random.sample(['Drama', 'Comedy', 'Action', 'Thriller', 'Romance', 
                                    'Sci-Fi', 'Horror', 'Documentary'], random.randint(2, 4)),
            'total_credits': num_credits,
        },
        'physical_attributes': {
            'build': random.choice(['slim', 'athletic', 'average', 'muscular', 'heavy']),
            'hair_color': random.choice(['black', 'brown', 'blonde', 'red', 'gray', 'white']),
            'eye_color': random.choice(['brown', 'blue', 'green', 'hazel', 'gray']),
        },
        'personality_traits': personality,
        'source': 'imdb',
        'imdb_id': str(actor_row['nconst']),
        'professions': professions[:3],  # Store original professions
    }
    
    return profile

def generate_embeddings_batch(profiles: List[Dict], batch_size: int = 10):
    """Generate embeddings for profiles in batches"""
    print(f"🔮 Generating embeddings for {len(profiles)} profiles...")
    
    all_embeddings = []
    
    for i in range(0, len(profiles), batch_size):
        batch = profiles[i:i + batch_size]
        batch_num = i//batch_size + 1
        total_batches = (len(profiles)-1)//batch_size + 1
        print(f"  Batch {batch_num}/{total_batches}...", end='\r')
        
        texts = []
        for profile in batch:
            text = f"""
            Name: {profile['name']}
            Age: {profile['demographics']['age']}
            Gender: {profile['demographics']['gender']}
            Ethnicity: {profile['demographics']['ethnicity']}
            Skills: {', '.join(profile['skills'])}
            Experience: {profile['experience']['years']} years
            Notable Work: {profile['experience']['notable_work']}
            Genres: {', '.join(profile['experience']['genres'])}
            Personality: {', '.join(profile['personality_traits'])}
            Build: {profile['physical_attributes']['build']}
            Professions: {', '.join(profile['professions'])}
            """
            texts.append(text.strip())
        
        try:
            response = client.embeddings.create(
                input=texts,
                model="gemini-embedding-001"
            )
            
            batch_embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embeddings)
            
        except Exception as e:
            print(f"\n❌ Error generating embeddings for batch {batch_num}: {e}")
            # Use zero vectors as fallback
            all_embeddings.extend([[0.0] * 384 for _ in batch])
    
    print(f"\n✅ Generated {len(all_embeddings)} embeddings")
    return all_embeddings

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Process IMDb data to create talent profiles")
    parser.add_argument('--num-profiles', type=int, default=500, 
                       help='Number of profiles to generate (default: 500)')
    parser.add_argument('--skip-embeddings', action='store_true',
                       help='Skip embedding generation (faster, for testing)')
    
    args = parser.parse_args()
    
    print("🎬 IMDb Dataset → Talent Profiles")
    print("=" * 60)
    
    # Load IMDb data
    actors_df = load_imdb_actors(max_actors=args.num_profiles)
    
    print(f"\n🎭 Creating {len(actors_df)} actor profiles...")
    
    # Create profiles
    profiles = []
    for idx, (_, actor_row) in enumerate(actors_df.iterrows()):
        try:
            profile = create_profile_from_imdb(actor_row, idx + 2000)  # Start IDs at 2000
            profiles.append(profile)
        except Exception as e:
            print(f"⚠️  Error creating profile for {actor_row.get('primaryName', 'Unknown')}: {e}")
            continue
    
    print(f"✅ Created {len(profiles)} profiles")
    
    # Save profiles to JSON
    profiles_dir = Path("data/talent_profiles")
    profiles_dir.mkdir(parents=True, exist_ok=True)
    
    profiles_file = profiles_dir / "imdb_profiles.json"
    with open(profiles_file, 'w') as f:
        json.dump(profiles, f, indent=2)
    
    print(f"✅ Saved {len(profiles)} profiles to {profiles_file}")
    
    # Generate embeddings
    if not args.skip_embeddings:
        embeddings = generate_embeddings_batch(profiles)
        
        # Store in ChromaDB
        print("\n💾 Storing in ChromaDB...")
        
        ids = [p['id'] for p in profiles]
        metadatas = [
            {
                'name': p['name'],
                'age': p['demographics']['age'],
                'gender': p['demographics']['gender'],
                'ethnicity': p['demographics']['ethnicity'],
                'experience_years': p['experience']['years'],
                'source': 'imdb',
                'imdb_id': p['imdb_id']
            }
            for p in profiles
        ]
        
        try:
            chroma_client.add_talent_profiles_batch(
                talent_ids=ids,
                embeddings=embeddings,
                metadatas=metadatas
            )
            print(f"✅ Stored {len(profiles)} profiles in ChromaDB")
        except Exception as e:
            print(f"❌ Error storing in ChromaDB: {e}")
    else:
        print("\n⏭️  Skipped embedding generation")
    
    # Print summary
    print("\n" + "=" * 60)
    print("✅ IMDb Dataset Processing Complete!")
    print(f"\n📊 Summary:")
    print(f"  - Actors processed: {len(actors_df)}")
    print(f"  - Profiles created: {len(profiles)}")
    if not args.skip_embeddings:
        print(f"  - Embeddings generated: {len(embeddings)}")
    
    print(f"\n📁 Profiles saved to: {profiles_file}")
    if not args.skip_embeddings:
        print(f"💾 Embeddings stored in ChromaDB")
    
    # Statistics
    gender_counts = defaultdict(int)
    for p in profiles:
        gender_counts[p['demographics']['gender']] += 1
    
    print(f"\n📊 Gender Distribution:")
    for gender, count in sorted(gender_counts.items()):
        print(f"  - {gender}: {count} ({count/len(profiles)*100:.1f}%)")
    
    ages = [p['demographics']['age'] for p in profiles]
    print(f"\n📊 Age Range: {min(ages)} - {max(ages)} (avg: {sum(ages)/len(ages):.1f})")
    
    experience = [p['experience']['years'] for p in profiles]
    print(f"📊 Experience Range: {min(experience)} - {max(experience)} years (avg: {sum(experience)/len(experience):.1f})")
    
    # Get current total from ChromaDB
    if not args.skip_embeddings:
        try:
            collection = chroma_client.get_or_create_talent_collection()
            total_count = collection.count()
            print(f"\n🎯 Total Profiles in Database: {total_count}")
        except:
            pass
    
    print("\n🎯 Next Steps:")
    print("  1. Test matching: Visit http://localhost:5173")
    print("  2. Upload a script and see IMDb-based matches!")
    print("  3. Add more profiles: python utils/process_imdb_data.py --num-profiles 1000")

if __name__ == "__main__":
    main()

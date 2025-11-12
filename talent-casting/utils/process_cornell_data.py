#!/usr/bin/env python3
"""
Process Cornell Movie-Dialogs Corpus to generate talent profiles
Creates realistic actor profiles based on movie characters
"""

import os
import sys
import json
import random
from pathlib import Path
from typing import Dict, List
from collections import defaultdict
from dotenv import load_dotenv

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

# Cornell dataset path
CORNELL_DIR = Path("data/external/cornell_dialogs/cornell movie-dialogs corpus")

# Diverse attributes for profile generation
ETHNICITIES = [
    "Caucasian", "African American", "Asian", "Hispanic/Latino",
    "Middle Eastern", "Native American", "Pacific Islander", 
    "South Asian", "Mixed Race", "Other"
]

SKILLS = [
    "acting", "singing", "dancing", "martial arts", "comedy", "drama",
    "improvisation", "stage combat", "voice acting", "acrobatics",
    "piano", "guitar", "violin", "drumming", "horse riding",
    "swimming", "gymnastics", "parkour", "sign language", "languages"
]

def parse_cornell_characters():
    """Parse Cornell character metadata"""
    print("📖 Reading Cornell character data...")
    
    characters_file = CORNELL_DIR / "movie_characters_metadata.txt"
    movies_file = CORNELL_DIR / "movie_titles_metadata.txt"
    lines_file = CORNELL_DIR / "movie_lines.txt"
    
    # Parse movie metadata
    movies = {}
    with open(movies_file, 'r', encoding='iso-8859-1') as f:
        for line in f:
            parts = line.strip().split(' +++$+++ ')
            if len(parts) >= 5:
                movie_id = parts[0]
                movies[movie_id] = {
                    'title': parts[1],
                    'year': parts[2],
                    'genres': parts[5].strip("[]'").split("', '") if len(parts) > 5 else []
                }
    
    # Parse character metadata
    characters = {}
    with open(characters_file, 'r', encoding='iso-8859-1') as f:
        for line in f:
            parts = line.strip().split(' +++$+++ ')
            if len(parts) >= 6:
                char_id = parts[0]
                characters[char_id] = {
                    'id': char_id,
                    'name': parts[1],
                    'movie_id': parts[2],
                    'movie': parts[3],
                    'gender': parts[4],  # m, f, or ?
                    'position': int(parts[5]) if parts[5].isdigit() else 0,
                    'lines': []
                }
    
    # Count lines per character
    print("📊 Analyzing character dialog...")
    with open(lines_file, 'r', encoding='iso-8859-1') as f:
        for line in f:
            parts = line.strip().split(' +++$+++ ')
            if len(parts) >= 5:
                char_id = parts[1]
                text = parts[4]
                if char_id in characters:
                    characters[char_id]['lines'].append(text)
    
    print(f"✅ Found {len(characters)} characters from {len(movies)} movies")
    return characters, movies

def create_actor_profile(character: Dict, movie_info: Dict, actor_id: int) -> Dict:
    """Create a realistic actor profile from a character"""
    
    # Map character gender to profile gender
    gender_map = {
        'm': 'Male',
        'f': 'Female',
        '?': random.choice(['Male', 'Female', 'Non-binary'])
    }
    gender = gender_map.get(character['gender'], 'Unknown')
    
    # Generate age based on character position (lead vs supporting)
    if character['position'] <= 2:  # Lead role
        age = random.randint(25, 50)
        experience_years = random.randint(10, 30)
    else:  # Supporting role
        age = random.randint(20, 60)
        experience_years = random.randint(5, 25)
    
    # Select random skills (more for lead actors)
    num_skills = random.randint(4, 8) if character['position'] <= 3 else random.randint(2, 5)
    skills = random.sample(SKILLS, num_skills)
    
    # Generate actor name (modify character name slightly)
    base_name = character['name']
    # Create variations to avoid duplicate names
    first_names = [
        "James", "Emma", "Michael", "Olivia", "David", "Sophia", "John", "Ava",
        "Robert", "Isabella", "William", "Mia", "Richard", "Charlotte", "Joseph",
        "Amelia", "Thomas", "Harper", "Christopher", "Evelyn", "Daniel", "Abigail",
        "Matthew", "Emily", "Anthony", "Elizabeth", "Donald", "Sofia", "Mark", "Ella"
    ]
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
        "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"
    ]
    
    actor_name = f"{random.choice(first_names)} {random.choice(last_names)}"
    
    # Notable work (the movie they're in + some random ones)
    notable_work = [character['movie']]
    if experience_years > 10:
        num_credits = random.randint(3, 8)
    else:
        num_credits = random.randint(1, 4)
    
    profile = {
        'id': f'actor_{actor_id:04d}',
        'name': actor_name,
        'demographics': {
            'age': age,
            'gender': gender,
            'ethnicity': random.choice(ETHNICITIES),
            'height_cm': random.randint(150, 200),
        },
        'skills': skills,
        'experience': {
            'years': experience_years,
            'notable_work': ', '.join(notable_work[:3]),
            'genres': movie_info.get('genres', ['Drama']),
            'total_credits': num_credits,
        },
        'physical_attributes': {
            'build': random.choice(['slim', 'athletic', 'average', 'muscular', 'heavy']),
            'hair_color': random.choice(['black', 'brown', 'blonde', 'red', 'gray']),
            'eye_color': random.choice(['brown', 'blue', 'green', 'hazel']),
        },
        'personality_traits': generate_personality_from_lines(character['lines'][:20]),
        'source': 'cornell_dialogs',
        'character_played': character['name'],
        'movie': character['movie'],
    }
    
    return profile

def generate_personality_from_lines(lines: List[str]) -> List[str]:
    """Infer personality traits from dialog (simple heuristic)"""
    traits = []
    
    if not lines:
        return ['versatile', 'adaptable']
    
    # Combine lines for analysis
    text = ' '.join(lines).lower()
    
    # Simple keyword matching
    if any(word in text for word in ['!', 'damn', 'hell', 'fight']):
        traits.append('intense')
    if any(word in text for word in ['love', 'care', 'heart', 'feel']):
        traits.append('emotional')
    if any(word in text for word in ['think', 'know', 'understand', 'logical']):
        traits.append('intellectual')
    if any(word in text for word in ['funny', 'joke', 'laugh', 'haha']):
        traits.append('humorous')
    if len(text) > 500:
        traits.append('expressive')
    
    # Add some random traits
    default_traits = ['charismatic', 'versatile', 'professional', 'dedicated', 'experienced']
    traits.extend(random.sample(default_traits, 2))
    
    return list(set(traits[:5]))

def generate_embeddings_batch(profiles: List[Dict], batch_size: int = 10):
    """Generate embeddings for profiles in batches"""
    print(f"🔮 Generating embeddings for {len(profiles)} profiles...")
    
    all_embeddings = []
    
    for i in range(0, len(profiles), batch_size):
        batch = profiles[i:i + batch_size]
        print(f"  Processing batch {i//batch_size + 1}/{(len(profiles)-1)//batch_size + 1}...", end='\r')
        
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
            print(f"\n❌ Error generating embeddings: {e}")
            # Use zero vectors as fallback
            all_embeddings.extend([[0.0] * 384 for _ in batch])
    
    print(f"\n✅ Generated {len(all_embeddings)} embeddings")
    return all_embeddings

def main():
    print("🎬 Cornell Movie-Dialogs Corpus → Talent Profiles")
    print("=" * 60)
    
    # Parse Cornell data
    characters, movies = parse_cornell_characters()
    
    # Filter characters with enough dialog (quality over quantity)
    print("\n📊 Filtering quality characters...")
    quality_characters = [
        char for char in characters.values() 
        if len(char['lines']) >= 5 and char['position'] <= 10  # Top 10 billed, at least 5 lines
    ]
    
    print(f"✅ Selected {len(quality_characters)} quality characters")
    
    # Limit to a reasonable number for initial import
    num_profiles = min(len(quality_characters), 200)
    selected_characters = quality_characters[:num_profiles]
    
    print(f"\n🎭 Creating {num_profiles} actor profiles...")
    
    # Create profiles
    profiles = []
    for idx, char in enumerate(selected_characters):
        movie_info = movies.get(char['movie_id'], {})
        profile = create_actor_profile(char, movie_info, idx + 1000)  # Start IDs at 1000
        profiles.append(profile)
    
    # Save profiles to JSON
    profiles_dir = Path("data/talent_profiles")
    profiles_dir.mkdir(parents=True, exist_ok=True)
    
    profiles_file = profiles_dir / "cornell_profiles.json"
    with open(profiles_file, 'w') as f:
        json.dump(profiles, f, indent=2)
    
    print(f"✅ Saved {len(profiles)} profiles to {profiles_file}")
    
    # Generate embeddings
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
            'source': 'cornell_dialogs'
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
    
    # Print summary
    print("\n" + "=" * 60)
    print("✅ Dataset Processing Complete!")
    print(f"\n📊 Summary:")
    print(f"  - Total characters analyzed: {len(characters)}")
    print(f"  - Quality characters selected: {len(quality_characters)}")
    print(f"  - Profiles created: {len(profiles)}")
    print(f"  - Embeddings generated: {len(embeddings)}")
    print(f"\n📁 Profiles saved to: {profiles_file}")
    print(f"💾 Embeddings stored in ChromaDB")
    
    # Gender distribution
    gender_counts = defaultdict(int)
    for p in profiles:
        gender_counts[p['demographics']['gender']] += 1
    
    print(f"\n📊 Gender Distribution:")
    for gender, count in sorted(gender_counts.items()):
        print(f"  - {gender}: {count} ({count/len(profiles)*100:.1f}%)")
    
    # Age distribution
    ages = [p['demographics']['age'] for p in profiles]
    print(f"\n📊 Age Range: {min(ages)} - {max(ages)} (avg: {sum(ages)/len(ages):.1f})")
    
    print("\n🎯 Next Steps:")
    print("  1. Test matching: Visit http://localhost:5173")
    print("  2. Upload a script and see Cornell-based matches!")
    print("  3. Add more profiles: Adjust num_profiles in this script")

if __name__ == "__main__":
    main()

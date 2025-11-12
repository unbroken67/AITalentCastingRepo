#!/usr/bin/env python3
"""
Generate synthetic talent profiles for demo purposes
Creates 75-100 diverse talent profiles with embeddings
"""

import json
import os
from faker import Faker
import random
from openai import OpenAI
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.chroma_client import chroma_client

fake = Faker()

# LLM Gateway configuration from environment
LLM_GATEWAY_URL = os.getenv("LLM_GATEWAY_URL", "http://localhost:4000")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")

if not LLM_API_KEY:
    raise ValueError("LLM_API_KEY not found. Please set it in your .env file.")

client = OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_GATEWAY_URL
)

# Diverse talent attributes
SKILLS = [
    "acting", "singing", "dancing", "martial arts", "comedy", "drama",
    "improvisation", "stage combat", "voice acting", "acrobatics",
    "piano", "guitar", "violin", "drumming", "horse riding",
    "swimming", "gymnastics", "parkour", "sign language", "languages"
]

GENRES = [
    "drama", "comedy", "action", "thriller", "horror", "romance",
    "sci-fi", "fantasy", "musical", "western", "historical", "crime"
]

ETHNICITIES = [
    "Asian", "Black", "Hispanic/Latino", "White", "Middle Eastern",
    "Pacific Islander", "Native American", "Mixed/Multiracial"
]

BUILDS = ["slim", "athletic", "average", "muscular", "petite", "tall"]

def generate_embedding(text):
    """Generate embedding using LLM Gateway"""
    try:
        response = client.embeddings.create(
            model="gemini-embedding-001",
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"❌ Error generating embedding: {e}")
        return None

def generate_talent_profile():
    """Generate a single realistic talent profile"""
    gender = random.choice(["Male", "Female", "Non-binary"])
    age = random.randint(18, 65)
    years_exp = min(age - 18, random.randint(0, 30))
    
    # Select 2-5 random skills
    num_skills = random.randint(2, 5)
    skills = random.sample(SKILLS, num_skills)
    
    # Select 1-3 genres
    num_genres = random.randint(1, 3)
    genres = random.sample(GENRES, num_genres)
    
    profile = {
        "id": f"talent_{fake.uuid4()[:8]}",
        "name": fake.name(),
        "demographics": {
            "age": age,
            "gender": gender,
            "ethnicity": random.choice(ETHNICITIES),
            "location": f"{fake.city()}, {fake.state()}"
        },
        "skills": skills,
        "experience": {
            "years": years_exp,
            "notable_roles": [
                f"{fake.job()} in '{fake.catch_phrase()}'" 
                for _ in range(random.randint(1, 4))
            ],
            "genres": genres
        },
        "physical_attributes": {
            "height": f"{random.randint(5, 6)}'{random.randint(0, 11)}\"",
            "build": random.choice(BUILDS),
            "distinctive_features": random.sample(
                ["blue eyes", "tattoos", "deep voice", "athletic", 
                 "distinctive laugh", "expressive face", "commanding presence"],
                random.randint(1, 3)
            )
        },
        "portfolio": {
            "headshot_url": f"https://thispersondoesnotexist.com/image?id={random.randint(1, 10000)}",
            "reel_url": f"https://example.com/reels/{fake.uuid4()}",
            "resume_url": f"https://example.com/resumes/{fake.uuid4()}"
        },
        "agent_status": random.choice(["active", "active", "active", "seeking", "unavailable"])
    }
    
    return profile

def create_profile_text(profile):
    """Create searchable text from profile for embedding"""
    text_parts = [
        profile["name"],
        f"Age {profile['demographics']['age']}",
        profile['demographics']['gender'],
        profile['demographics']['ethnicity'],
        f"{profile['experience']['years']} years experience",
        f"Skills: {', '.join(profile['skills'])}",
        f"Genres: {', '.join(profile['experience']['genres'])}",
        f"Build: {profile['physical_attributes']['build']}",
        f"Features: {', '.join(profile['physical_attributes']['distinctive_features'])}"
    ]
    return " | ".join(text_parts)

def main():
    """Generate and store talent profiles"""
    print("🎭 Generating Talent Profiles...\n")
    
    num_profiles = 75
    profiles = []
    talent_ids = []
    embeddings = []
    metadatas = []
    
    for i in range(num_profiles):
        print(f"Generating profile {i+1}/{num_profiles}...", end="\r")
        
        profile = generate_talent_profile()
        profile_text = create_profile_text(profile)
        
        # Generate embedding
        embedding = generate_embedding(profile_text)
        if embedding is None:
            print(f"\n⚠️  Skipping profile {i+1} due to embedding error")
            continue
        
        # Prepare for ChromaDB
        talent_ids.append(profile["id"])
        embeddings.append(embedding)
        metadatas.append({
            "name": profile["name"],
            "age": profile["demographics"]["age"],
            "gender": profile["demographics"]["gender"],
            "ethnicity": profile["demographics"]["ethnicity"],
            "skills": json.dumps(profile["skills"]),
            "experience_years": profile["experience"]["years"],
            "profile_json": json.dumps(profile)
        })
        
        profiles.append(profile)
    
    print(f"\n✅ Generated {len(profiles)} profiles")
    
    # Save to JSON file
    print("\n💾 Saving profiles to file...")
    os.makedirs("data/talent_profiles", exist_ok=True)
    with open("data/talent_profiles/profiles.json", "w") as f:
        json.dump(profiles, f, indent=2)
    print("✅ Saved to data/talent_profiles/profiles.json")
    
    # Store in ChromaDB
    print("\n🔮 Storing embeddings in ChromaDB...")
    chroma_client.add_talent_profiles_batch(talent_ids, embeddings, metadatas)
    print(f"✅ Stored {len(talent_ids)} profiles in ChromaDB")
    
    # Print sample statistics
    print("\n📊 Profile Statistics:")
    print(f"  Total profiles: {len(profiles)}")
    
    ethnicities_count = {}
    for p in profiles:
        eth = p["demographics"]["ethnicity"]
        ethnicities_count[eth] = ethnicities_count.get(eth, 0) + 1
    
    print("\n  Diversity breakdown:")
    for eth, count in sorted(ethnicities_count.items()):
        print(f"    {eth}: {count}")
    
    print("\n✨ Sample data generation complete!")

if __name__ == "__main__":
    main()
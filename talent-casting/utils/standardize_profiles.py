#!/usr/bin/env python3
"""
Standardize all talent profiles to match the synthetic profile format
"""

import json
import os
import random

def standardize_profile(profile, source):
    """Convert any profile format to the standard synthetic format"""
    
    # Start with basic fields
    standardized = {
        "id": profile.get("id"),
        "name": profile.get("name"),
        "demographics": {},
        "skills": profile.get("skills", []),
        "experience": {},
        "physical_attributes": {},
        "portfolio": {},
        "agent_status": "active"
    }
    
    # Demographics
    demo = profile.get("demographics", {})
    standardized["demographics"] = {
        "age": demo.get("age", random.randint(25, 65)),
        "gender": demo.get("gender", "Unknown"),
        "ethnicity": demo.get("ethnicity", "Open"),
        "location": demo.get("location", f"{random.choice(['Los Angeles', 'New York', 'Chicago', 'Atlanta'])}, {random.choice(['CA', 'NY', 'IL', 'GA'])}")
    }
    
    # Experience
    exp = profile.get("experience", {})
    
    # Convert notable_work to notable_roles format
    notable_roles = []
    if "notable_roles" in exp:
        notable_roles = exp["notable_roles"]
    elif "notable_work" in exp:
        # Convert single work to roles list
        work = exp["notable_work"]
        notable_roles = [f"Performance in '{work}'"]
    
    # If no notable roles, generate generic ones
    if not notable_roles:
        notable_roles = [f"Various roles in {profile.get('source', 'production')}"]
    
    standardized["experience"] = {
        "years": exp.get("years", 0),
        "notable_roles": notable_roles[:4],  # Limit to 4 roles
        "genres": exp.get("genres", ["drama"])
    }
    
    # Physical attributes
    phys = profile.get("physical_attributes", {})
    
    # Convert height_cm to feet/inches if needed
    height = phys.get("height")
    if not height and "height_cm" in demo:
        cm = demo["height_cm"]
        total_inches = cm / 2.54
        feet = int(total_inches // 12)
        inches = int(total_inches % 12)
        height = f"{feet}'{inches}\""
    elif not height:
        height = f"{random.randint(5, 6)}'{random.randint(0, 11)}\""
    
    # Distinctive features
    distinctive_features = phys.get("distinctive_features", [])
    if not distinctive_features:
        # Generate from available data
        features = []
        if "eye_color" in phys:
            features.append(f"{phys['eye_color']} eyes")
        if "hair_color" in phys:
            features.append(f"{phys['hair_color']} hair")
        
        # Add personality traits as features if available
        if "personality_traits" in profile:
            features.extend(profile["personality_traits"][:2])
        
        # Add some defaults if still empty
        if not features:
            features = random.sample([
                "expressive face", "commanding presence", "athletic",
                "distinctive voice", "charismatic"
            ], 2)
        
        distinctive_features = features[:3]
    
    standardized["physical_attributes"] = {
        "height": height,
        "build": phys.get("build", "average"),
        "distinctive_features": distinctive_features
    }
    
    # Portfolio
    standardized["portfolio"] = {
        "headshot_url": profile.get("portfolio", {}).get("headshot_url", f"https://example.com/headshots/{profile['id']}.jpg"),
        "reel_url": profile.get("portfolio", {}).get("reel_url", f"https://example.com/reels/{profile['id']}.mp4"),
        "resume_url": profile.get("portfolio", {}).get("resume_url", f"https://example.com/resumes/{profile['id']}.pdf")
    }
    
    return standardized

def standardize_file(input_file, output_file):
    """Standardize all profiles in a JSON file"""
    print(f"\n📂 Processing: {input_file}")
    
    with open(input_file, 'r') as f:
        profiles = json.load(f)
    
    print(f"   Found {len(profiles)} profiles")
    
    # Determine source from filename
    if 'cornell' in input_file:
        source = 'cornell_dialogs'
    elif 'imdb' in input_file:
        source = 'imdb'
    else:
        source = 'synthetic'
    
    # Standardize each profile
    standardized_profiles = []
    for profile in profiles:
        try:
            std_profile = standardize_profile(profile, source)
            standardized_profiles.append(std_profile)
        except Exception as e:
            print(f"   ⚠️  Error standardizing {profile.get('name', 'Unknown')}: {e}")
            continue
    
    # Save standardized profiles
    with open(output_file, 'w') as f:
        json.dump(standardized_profiles, f, indent=2)
    
    print(f"   ✅ Saved {len(standardized_profiles)} standardized profiles to: {output_file}")
    
    return len(standardized_profiles)

def main():
    """Standardize all profile files"""
    print("=" * 70)
    print("PROFILE STANDARDIZATION")
    print("=" * 70)
    
    data_dir = "data/talent_profiles"
    
    files_to_standardize = [
        ("data/talent_profiles/cornell_profiles.json", "data/talent_profiles/cornell_profiles_standardized.json"),
        ("data/talent_profiles/imdb_profiles.json", "data/talent_profiles/imdb_profiles_standardized.json"),
    ]
    
    total = 0
    for input_file, output_file in files_to_standardize:
        if os.path.exists(input_file):
            count = standardize_file(input_file, output_file)
            total += count
        else:
            print(f"⚠️  File not found: {input_file}")
    
    print("\n" + "=" * 70)
    print("STANDARDIZATION COMPLETE")
    print("=" * 70)
    print(f"✅ Total profiles standardized: {total}")
    print(f"\nStandardized files created:")
    print(f"  - cornell_profiles_standardized.json")
    print(f"  - imdb_profiles_standardized.json")
    print(f"\nOriginal files preserved for reference")

if __name__ == "__main__":
    main()

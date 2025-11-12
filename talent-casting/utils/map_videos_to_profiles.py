#!/usr/bin/env python3
"""
Map video auditions to talent profiles based on gender
Reuses the 6 sample videos across all 775 profiles
"""

import json
import os
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def load_profiles():
    """Load all profiles from JSON files"""
    data_dir = Path("data/talent_profiles")
    profile_files = [
        data_dir / "profiles.json",
        data_dir / "cornell_profiles_standardized.json",
        data_dir / "imdb_profiles_standardized.json"
    ]
    
    all_profiles = []
    for json_file in profile_files:
        if json_file.exists():
            with open(json_file, 'r') as f:
                profiles = json.load(f)
                all_profiles.extend(profiles)
                print(f"   Loaded {len(profiles)} profiles from {json_file.name}")
        else:
            print(f"   ⚠️  File not found: {json_file}")
    
    return all_profiles

def get_video_files():
    """Get available video files from auditions/samples directory"""
    video_dir = Path("data/auditions/samples")
    
    if not video_dir.exists():
        print(f"⚠️  Video directory not found: {video_dir}")
        return {}
    
    # List all MP4 files
    video_files = list(video_dir.glob("*.mp4"))
    
    print(f"\n📹 Found {len(video_files)} video files:")
    for vf in video_files:
        print(f"   - {vf.name}")
    
    # Categorize by gender based on filename pattern
    # You can adjust this logic based on your video naming convention
    male_videos = []
    female_videos = []
    
    for vf in video_files:
        name_lower = vf.name.lower()
        # Simple heuristic - adjust as needed
        if any(keyword in name_lower for keyword in ['male', 'man', 'boy', 'guy', 'actor']):
            male_videos.append(vf)
        elif any(keyword in name_lower for keyword in ['female', 'woman', 'girl', 'actress']):
            female_videos.append(vf)
        else:
            # If can't determine, add to both
            male_videos.append(vf)
            female_videos.append(vf)
    
    # If no gender-specific videos, use all for both
    if not male_videos:
        male_videos = video_files
    if not female_videos:
        female_videos = video_files
    
    return {
        'male': male_videos,
        'female': female_videos,
        'all': video_files
    }

def map_videos_to_profiles(profiles, videos):
    """Create mapping of talent_id to video file"""
    mappings = []
    stats = defaultdict(int)
    video_usage = defaultdict(int)
    
    print(f"\n🎬 Mapping videos to {len(profiles)} profiles...")
    
    for profile in profiles:
        # Get gender (lowercase for matching)
        gender = profile.get('demographics', {}).get('gender', 'unknown').lower()
        
        # Normalize gender
        if gender in ['female', 'f']:
            gender_key = 'female'
        elif gender in ['male', 'm']:
            gender_key = 'male'
        else:
            gender_key = 'all'  # Use any video for unknown gender
        
        # Get video list for this gender
        video_list = videos.get(gender_key, videos['all'])
        
        if not video_list:
            print(f"   ⚠️  No videos available for {profile['name']} (gender: {gender})")
            continue
        
        # Assign video in round-robin fashion
        video_index = stats[gender_key] % len(video_list)
        assigned_video = video_list[video_index]
        
        mapping = {
            'talent_id': profile['id'],
            'talent_name': profile['name'],
            'gender': gender,
            'video_filename': assigned_video.name,
            'video_path': str(assigned_video.absolute())
        }
        
        mappings.append(mapping)
        stats[gender_key] += 1
        video_usage[assigned_video.name] += 1
    
    return mappings, stats, video_usage

def save_mappings(mappings, output_file):
    """Save video mappings to JSON file"""
    with open(output_file, 'w') as f:
        json.dump(mappings, f, indent=2)
    print(f"\n💾 Saved {len(mappings)} mappings to: {output_file}")

def print_statistics(stats, video_usage):
    """Print mapping statistics"""
    print("\n📊 Mapping Statistics:")
    print(f"   Total profiles mapped: {sum(stats.values())}")
    print(f"   Female profiles: {stats.get('female', 0)}")
    print(f"   Male profiles: {stats.get('male', 0)}")
    print(f"   Unknown gender: {stats.get('all', 0)}")
    
    print("\n📹 Video Usage:")
    for video, count in sorted(video_usage.items()):
        print(f"   {video}: {count} profiles")

def main():
    print("=" * 70)
    print("VIDEO-TO-PROFILE MAPPING")
    print("=" * 70)
    print("This will map 6 sample videos to all 775 profiles based on gender")
    print("=" * 70)
    
    # Load profiles
    print("\n📂 Loading profiles...")
    profiles = load_profiles()
    print(f"   Total profiles loaded: {len(profiles)}")
    
    # Get video files
    videos = get_video_files()
    
    if not videos['all']:
        print("\n❌ No video files found!")
        print("   Please ensure videos are in: data/auditions/samples/")
        return
    
    print(f"\n   Videos for male profiles: {len(videos['male'])} files")
    print(f"   Videos for female profiles: {len(videos['female'])} files")
    
    # Create mappings
    mappings, stats, video_usage = map_videos_to_profiles(profiles, videos)
    
    # Save mappings
    output_file = "data/auditions/video_profile_mappings.json"
    save_mappings(mappings, output_file)
    
    # Print statistics
    print_statistics(stats, video_usage)
    
    print("\n" + "=" * 70)
    print("MAPPING COMPLETE")
    print("=" * 70)
    print(f"✅ Mappings saved to: {output_file}")
    print("   Use this file to link videos to candidates during matching")

if __name__ == "__main__":
    main()

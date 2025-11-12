#!/usr/bin/env python3
"""
Setup Test Videos for Video Analysis Testing

This script populates VideoAudition records in the database for testing.

MANUAL STEP REQUIRED:
1. Download 5-10 short acting videos manually from:
   - https://www.pexels.com/videos/search/acting/
   - https://www.pexels.com/videos/search/audition/
   - https://pixabay.com/videos/search/acting/
   
2. Save them to: talent-casting/data/auditions/samples/
   Name them: sample_1.mp4, sample_2.mp4, sample_3.mp4, etc.

3. Run this script: python utils/setup_test_videos.py

The script will:
- Find shortlisted candidates (or create some test shortlists)
- Assign videos to them by creating VideoAudition records
- Copy sample videos to individual candidate files
"""

import os
import sys
import shutil
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import SessionLocal
from database.models import Candidate, VideoAudition, Role
import uuid

# Configuration
SAMPLES_DIR = "data/auditions/samples"
OUTPUT_DIR = "data/auditions"
NUM_CANDIDATES_TO_SETUP = 20  # Start with 20 for testing

def main():
    print("🎬 Setting up test videos for video analysis")
    print("=" * 60)
    
    # Check if samples directory exists
    if not os.path.exists(SAMPLES_DIR):
        print(f"❌ Error: Samples directory not found: {SAMPLES_DIR}")
        print("\nPlease create it and add sample videos:")
        print(f"  mkdir -p {SAMPLES_DIR}")
        print("\nThen download 5-10 videos from:")
        print("  - https://www.pexels.com/videos/search/acting/")
        print("  - https://pixabay.com/videos/search/audition/")
        print("\nSave them as: sample_1.mp4, sample_2.mp4, etc.")
        return
    
    # Get sample video files
    sample_files = sorted([f for f in os.listdir(SAMPLES_DIR) if f.endswith('.mp4')])
    
    if not sample_files:
        print(f"❌ Error: No .mp4 files found in {SAMPLES_DIR}")
        print("\nPlease download sample videos and save as .mp4 files")
        return
    
    print(f"✅ Found {len(sample_files)} sample video(s):")
    for f in sample_files:
        size_mb = os.path.getsize(os.path.join(SAMPLES_DIR, f)) / (1024 * 1024)
        print(f"   - {f} ({size_mb:.2f} MB)")
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Connect to database
    db = SessionLocal()
    
    try:
        # Get candidates
        print(f"\n📊 Finding candidates...")
        
        # First, try to get shortlisted candidates
        candidates = db.query(Candidate).filter(
            Candidate.is_shortlisted == True
        ).limit(NUM_CANDIDATES_TO_SETUP).all()
        
        if not candidates:
            print("   No shortlisted candidates found. Using any candidates...")
            candidates = db.query(Candidate).limit(NUM_CANDIDATES_TO_SETUP).all()
        
        if not candidates:
            print("❌ No candidates found in database!")
            print("   Please run talent matching first to create candidates.")
            return
        
        print(f"✅ Found {len(candidates)} candidate(s) to setup")
        
        # Check for existing video records
        existing_videos = db.query(VideoAudition).filter(
            VideoAudition.candidate_id.in_([c.id for c in candidates])
        ).count()
        
        if existing_videos > 0:
            print(f"\n⚠️  Warning: {existing_videos} video record(s) already exist")
            response = input("   Do you want to recreate them? (y/n): ")
            if response.lower() != 'y':
                print("   Aborted.")
                return
            
            # Delete existing records
            db.query(VideoAudition).filter(
                VideoAudition.candidate_id.in_([c.id for c in candidates])
            ).delete(synchronize_session=False)
            db.commit()
            print("   ✅ Deleted existing video records")
        
        # Setup videos for each candidate
        print(f"\n🎥 Setting up videos...")
        videos_created = 0
        
        for i, candidate in enumerate(candidates):
            # Rotate through sample videos
            sample_file = sample_files[i % len(sample_files)]
            source_path = os.path.join(SAMPLES_DIR, sample_file)
            
            # Create unique filename for this candidate
            target_filename = f"{candidate.talent_id}_audition.mp4"
            target_path = os.path.join(OUTPUT_DIR, target_filename)
            
            # Copy video file
            try:
                shutil.copy2(source_path, target_path)
                file_size_mb = os.path.getsize(target_path) / (1024 * 1024)
            except Exception as e:
                print(f"   ❌ Error copying video for {candidate.talent_name}: {e}")
                continue
            
            # Create VideoAudition record
            video_record = VideoAudition(
                id=str(uuid.uuid4()),
                candidate_id=candidate.id,
                filename=target_filename,
                # Leave analysis fields as NULL - they'll be filled by analysis
                overall_score=None,
                recommendation=None,
                analysis_results=None
            )
            
            db.add(video_record)
            videos_created += 1
            
            print(f"   ✅ {i+1}/{len(candidates)}: {candidate.talent_name} → {target_filename} ({file_size_mb:.2f} MB)")
        
        # Commit all records
        db.commit()
        
        print(f"\n🎉 Success!")
        print(f"   Created {videos_created} video record(s)")
        print(f"   Videos saved to: {OUTPUT_DIR}")
        
        # Print next steps
        print(f"\n📋 Next Steps:")
        print(f"   1. Go to the frontend: http://localhost:5173")
        print(f"   2. Navigate to Talent Matching page")
        print(f"   3. If candidates aren't shortlisted, click the checkmark icons")
        print(f"   4. Click 'Analyze Videos' button")
        print(f"   5. Watch the progress bar")
        print(f"   6. Go to Reports → Video Analysis tab to see results")
        
        # Show which candidates have videos now
        print(f"\n👥 Candidates with videos:")
        for candidate in candidates[:10]:  # Show first 10
            role = db.query(Role).filter(Role.id == candidate.role_id).first()
            role_name = role.character_name if role else "Unknown Role"
            print(f"   - {candidate.talent_name} ({role_name})")
        if len(candidates) > 10:
            print(f"   ... and {len(candidates) - 10} more")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

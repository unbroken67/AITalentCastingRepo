"""
Background Video Analysis Tasks
Handles async video analysis for shortlisted candidates
"""

import asyncio
from typing import Dict, List
import sys
import os
from datetime import datetime
import uuid
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agent.tools import video_analyzer
from database.file_storage import file_storage

# In-memory task tracker (in production, use Redis or similar)
video_analysis_tasks = {}

# Load video mapping
VIDEO_MAPPING_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data/auditions/video_profile_mappings.json"
)

def load_video_mapping():
    """Load video-to-profile mapping from JSON file"""
    try:
        with open(VIDEO_MAPPING_PATH, 'r') as f:
            mappings = json.load(f)
            # Create dict: talent_id -> video_path
            return {m['talent_id']: m['video_path'] for m in mappings}
    except Exception as e:
        print(f"⚠️ Could not load video mappings: {e}")
        return {}

video_mapping = load_video_mapping()

class VideoAnalysisTask:
    """Track video analysis task status"""
    def __init__(self, task_id: str, candidate_ids: List[str], role_id: str):
        self.task_id = task_id
        self.candidate_ids = candidate_ids
        self.role_id = role_id
        self.status = "pending"  # pending, processing, completed, failed
        self.progress = 0
        self.total = len(candidate_ids)
        self.results = []
        self.started_at = datetime.utcnow()
        self.completed_at = None
        self.error = None

async def analyze_shortlisted_videos_background(
    task_id: str,
    candidate_ids: List[str],
    role_id: str,
    role_name: str,
    role_requirements: str
):
    """
    Analyze videos for shortlisted candidates in the background
    
    Args:
        task_id: Unique task identifier
        candidate_ids: List of candidate IDs to analyze
        role_id: Role ID they're being considered for
        role_name: Name of the role
        role_requirements: Role requirements for context
    """
    task = video_analysis_tasks.get(task_id)
    if not task:
        return
    
    try:
        task.status = "processing"

        # Get role to extract script_id
        role = file_storage.get_role(role_id)
        script_id = role.get("script_id") if role else None

        # Get script to extract project_id
        script = file_storage.get_script(script_id) if script_id else None
        project_id = script.get("project_id") if script else None

        for idx, talent_id in enumerate(candidate_ids):
            try:
                # Get candidate info from file storage (talent_id)
                candidates = file_storage.get_candidates_by_role(role_id)
                candidate = None
                for c in candidates:
                    if c.get("talent_id") == talent_id:
                        candidate = c
                        break

                if not candidate:
                    print(f"⚠️ Candidate {talent_id} not found, continuing with simulated data")
                    candidate = {"talent_id": talent_id, "talent_name": "Unknown", "id": talent_id}

                # Check if video exists for this candidate
                video = file_storage.get_video_by_candidate(candidate.get("id", talent_id))
                
                # Get video path from mapping or file storage
                video_path = None
                if talent_id in video_mapping:
                    video_path = video_mapping[talent_id]
                    if not os.path.exists(video_path):
                        print(f"⚠️ Video file not found: {video_path}")
                        video_path = None
                elif video and video.get("file_path") and os.path.exists(video.get("file_path")):
                    video_path = video.get("file_path")

                if not video_path:
                    print(f"⚠️ No video found for candidate {talent_id}")

                # Analyze video
                print(f"🎬 Analyzing video for candidate {talent_id} ({idx+1}/{len(candidate_ids)})")
                if video_path:
                    print(f"   📹 Video path: {video_path}")

                # Call the helper function directly (not the tool)
                analysis_result = video_analyzer.analyze_video_for_candidate(
                    candidate_id=str(talent_id),
                    role_name=role_name,
                    video_path=video_path,
                    role_requirements=role_requirements
                )
                
                # Save or update video audition record to file storage
                video_record = {
                    "id": video.get("id") if video else str(uuid.uuid4()),
                    "candidate_id": candidate.get("id", talent_id),
                    "task_id": task_id,  # Store task_id for querying
                    "role_id": role_id,  # Store role_id for context
                    "script_id": script_id,  # Store script_id to separate videos by script
                    "project_id": project_id,  # Store project_id for reports
                    "filename": f"audition_{talent_id}.mp4",
                    "file_path": video_path or f"/data/auditions/{talent_id}.mp4",
                    "analysis_results": analysis_result,
                    "overall_score": analysis_result.get("overall_score", 0),
                    "recommendation": analysis_result.get("recommendation", "maybe"),
                    "created_at": video.get("created_at") if video else datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat()
                }

                file_storage.create_video(video_record)

                # Add to results - include full analysis_results
                task.results.append({
                    "candidate_id": str(talent_id),
                    "candidate_name": candidate.get("talent_name", "Unknown"),
                    "overall_score": analysis_result.get("overall_score", 0),
                    "recommendation": analysis_result.get("recommendation", "maybe"),
                    "status": "completed",
                    "analysis_results": {
                        "performance_analysis": analysis_result.get("performance_analysis", {}),
                        "director_notes": analysis_result.get("director_notes", "")
                    }
                })
                
                # Update progress
                task.progress = idx + 1
                
                # Small delay to simulate processing time
                await asyncio.sleep(0.5)
                
            except Exception as e:
                print(f"Error analyzing video for candidate {talent_id}: {e}")
                task.results.append({
                    "candidate_id": str(talent_id),
                    "status": "failed",
                    "error": str(e)
                })

        task.status = "completed"
        task.completed_at = datetime.utcnow()
        
        print(f"✅ Video analysis completed for {len(task.results)} candidates")
        
    except Exception as e:
        task.status = "failed"
        task.error = str(e)
        task.completed_at = datetime.utcnow()
        print(f"❌ Video analysis task failed: {e}")

def start_video_analysis_task(
    candidate_ids: List[str],
    role_id: str,
    role_name: str,
    role_requirements: str
) -> str:
    """
    Start a background video analysis task
    
    Returns:
        task_id for tracking progress
    """
    task_id = str(uuid.uuid4())
    
    # Create task tracker
    task = VideoAnalysisTask(task_id, candidate_ids, role_id)
    video_analysis_tasks[task_id] = task
    
    # Start background task
    asyncio.create_task(analyze_shortlisted_videos_background(
        task_id,
        candidate_ids,
        role_id,
        role_name,
        role_requirements
    ))
    
    return task_id

def get_task_status(task_id: str) -> Dict:
    """Get status of a video analysis task"""
    task = video_analysis_tasks.get(task_id)
    
    if not task:
        return {"error": "Task not found"}
    
    return {
        "task_id": task.task_id,
        "status": task.status,
        "progress": task.progress,
        "total": task.total,
        "results": task.results,
        "started_at": task.started_at.isoformat() if task.started_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
        "error": task.error
    }

"""
Video Analysis Router
Handles video upload and audition analysis
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Body
from pydantic import BaseModel
from typing import List, Dict
import shutil
import os
import sys
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agent.tools.video_analyzer import analyze_audition_video
from database.file_storage import file_storage
from backend.services.video_analysis_service import start_video_analysis_task, get_task_status

router = APIRouter()


class AnalyzeShortlistRequest(BaseModel):
    """Request model for analyzing shortlisted candidates"""
    candidate_ids: List[str]
    role_id: str
    role_name: str
    role_requirements: str = ""


@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    candidate_id: str = Form(...),
    role_id: str = Form(...)
):
    """
    Upload and analyze an audition video
    
    Args:
        file: Video file (MP4, MOV, AVI)
        candidate_id: ID of the candidate
        role_id: ID of the role being auditioned for
    
    Returns:
        Analysis results with performance scores
    """
    try:
        # Validate file type
        allowed_extensions = ['.mp4', '.mov', '.avi', '.mkv']
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. Use MP4, MOV, or AVI."
            )
        
        # Generate unique ID
        audition_id = str(uuid.uuid4())
        
        # Save uploaded video
        upload_dir = f"./data/auditions/{audition_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"🎬 Analyzing audition video: {file.filename}...")
        
        # Analyze video with LangGraph tool
        # Note: For demo, we use simulated analysis
        analysis = analyze_audition_video.invoke({
            "video_path": file_path,
            "candidate_id": candidate_id,
            "role_id": role_id
        })
        
        # Calculate overall score
        scores = analysis.get("performance_scores", {})
        overall_score = (
            scores.get("delivery", {}).get("score", 0) +
            scores.get("emotion", {}).get("score", 0) +
            scores.get("technical", {}).get("score", 0) +
            scores.get("character_fit", {}).get("score", 0)
        ) / 4
        
        # Determine recommendation
        if overall_score >= 8:
            recommendation = "strong_yes"
        elif overall_score >= 6.5:
            recommendation = "yes"
        elif overall_score >= 5:
            recommendation = "maybe"
        else:
            recommendation = "no"
        
        # Save to file storage
        try:
            video_record = {
                "id": audition_id,
                "candidate_id": candidate_id,
                "filename": file.filename,
                "file_path": file_path,
                "analysis_results": analysis,
                "overall_score": overall_score,
                "recommendation": recommendation,
                "created_at": datetime.utcnow().isoformat()
            }
            file_storage.create_video(video_record)

            print(f"✅ Saved video analysis to file storage")

        except Exception as storage_error:
            print(f"⚠️ Storage error: {storage_error}")
        
        return {
            "success": True,
            "audition_id": audition_id,
            "candidate_id": candidate_id,
            "role_id": role_id,
            "filename": file.filename,
            "analysis": analysis,
            "overall_score": round(overall_score, 2),
            "recommendation": recommendation,
            "processing_time": analysis.get("video_metadata", {}).get("duration", 0)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error analyzing video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{audition_id}")
async def get_audition(audition_id: str):
    """
    Get audition analysis by ID
    """
    try:
        audition = file_storage.get_video(audition_id)

        if not audition:
            raise HTTPException(status_code=404, detail="Audition not found")

        return {
            "audition_id": audition.get("id"),
            "candidate_id": audition.get("candidate_id"),
            "filename": audition.get("filename"),
            "file_path": audition.get("file_path"),
            "analysis": audition.get("analysis_results"),
            "overall_score": float(audition.get("overall_score", 0)),
            "recommendation": audition.get("recommendation"),
            "created_at": audition.get("created_at")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/candidate/{candidate_id}")
async def get_candidate_auditions(candidate_id: str):
    """
    Get all auditions for a specific candidate
    """
    try:
        auditions = file_storage.get_videos_by_candidate(candidate_id)

        return {
            "candidate_id": candidate_id,
            "auditions": [
                {
                    "audition_id": a.get("id"),
                    "filename": a.get("filename"),
                    "overall_score": float(a.get("overall_score", 0)),
                    "recommendation": a.get("recommendation"),
                    "created_at": a.get("created_at")
                }
                for a in auditions
            ],
            "total": len(auditions)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-shortlist")
async def analyze_shortlisted_candidates(request: AnalyzeShortlistRequest):
    """
    Start background analysis of videos for shortlisted candidates
    
    This endpoint initiates background video analysis for casting directors.
    The analysis runs asynchronously and results can be checked via /analysis-status
    
    Args:
        candidate_ids: List of candidate IDs to analyze
        role_id: Role ID they're being considered for
        role_name: Name of the role
        role_requirements: Role requirements for context
    
    Returns:
        task_id for tracking progress
    """
    try:
        if not request.candidate_ids:
            raise HTTPException(status_code=400, detail="No candidates provided")
        
        # Optional: Validate candidates exist (just for logging, don't fail if not found)
        try:
            candidates = file_storage.get_candidates_by_role(request.role_id)
            found_ids = {c.get("talent_id") for c in candidates if c.get("talent_id")}
            missing_ids = set(request.candidate_ids) - found_ids
            if missing_ids:
                print(f"⚠️ Some candidates not in file storage (will analyze anyway): {missing_ids}")
        except Exception as e:
            print(f"⚠️ Could not validate candidates: {e}")
        
        # Start background analysis
        task_id = start_video_analysis_task(
            candidate_ids=request.candidate_ids,
            role_id=request.role_id,
            role_name=request.role_name,
            role_requirements=request.role_requirements
        )
        
        return {
            "success": True,
            "task_id": task_id,
            "message": f"Started video analysis for {len(request.candidate_ids)} candidates",
            "status_url": f"/api/v1/videos/analysis-status/{task_id}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error starting video analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis-status/{task_id}")
async def get_analysis_status(task_id: str):
    """
    Get status of a background video analysis task
    
    Returns progress, results, and completion status
    """
    try:
        status = get_task_status(task_id)
        
        if "error" in status and status["error"] == "Task not found":
            raise HTTPException(status_code=404, detail="Analysis task not found")
        
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis-results/{task_id}")
async def get_analysis_results(task_id: str):
    """
    Get detailed results of completed video analysis

    Returns full analysis data including scores and recommendations
    Retrieves data from persistent file storage instead of in-memory task status
    """
    try:
        # First check in-memory task status if available
        status = get_task_status(task_id)

        # If task exists in memory and not completed, return progress status
        if status and "error" not in status and status.get("status") != "completed":
            return {
                "status": status["status"],
                "progress": status["progress"],
                "total": status["total"],
                "message": "Analysis not yet completed"
            }

        # Query file storage for videos with this task_id
        videos = file_storage.get_videos_by_task(task_id)

        if not videos:
            # If no videos found, task might not exist or analysis hasn't started
            raise HTTPException(
                status_code=404,
                detail="No analysis results found for this task ID. The analysis may not have been completed or the task ID is invalid."
            )

        # Build results from stored video analysis data
        results = []
        for video in videos:
            # Get candidate info for name
            candidate = file_storage.get_candidate(video.get("candidate_id"))
            candidate_name = candidate.get("talent_name", "Unknown") if candidate else "Unknown"

            results.append({
                "candidate_id": str(video.get("candidate_id")),
                "candidate_name": candidate_name,
                "overall_score": float(video.get("overall_score", 0)),
                "recommendation": video.get("recommendation"),
                "status": "completed",
                "analysis_results": video.get("analysis_results"),
                "created_at": video.get("created_at")
            })

        return {
            "task_id": task_id,
            "status": "completed",
            "progress": len(results),
            "total": len(results),
            "results": results
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"⚠️ Error getting analysis results: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

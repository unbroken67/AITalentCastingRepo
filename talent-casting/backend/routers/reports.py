"""
Reports Router
Handles report generation and export
"""

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
import sys
import os
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.file_storage import file_storage

router = APIRouter()


class ReportRequest(BaseModel):
    """Request model for report generation"""
    script_id: str
    include_videos: bool = False
    include_diversity_metrics: bool = True


@router.post("/generate")
async def generate_report(request: ReportRequest):
    """
    Generate comprehensive casting report
    
    Args:
        script_id: ID of the script
        include_videos: Include video analysis in report
        include_diversity_metrics: Include diversity analytics
    
    Returns:
        Complete casting report with recommendations
    """
    try:
        db = SessionLocal()
        
        # Get script and project
        script = db.query(Script).filter(Script.id == request.script_id).first()
        
        if not script:
            raise HTTPException(status_code=404, detail="Script not found")
        
        project = db.query(Project).filter(Project.id == script.project_id).first()
        
        # Get roles and candidates
        roles = db.query(Role).filter(Role.script_id == request.script_id).all()
        
        role_matches = {}
        all_candidates = []
        
        for role in roles:
            candidates = db.query(Candidate).filter(
                Candidate.role_id == role.id
            ).order_by(Candidate.ranking).limit(10).all()
            
            role_matches[role.id] = {
                "role_name": role.character_name,
                "importance": role.importance,
                "requirements": role.requirements,
                "candidates": [
                    {
                        "talent_id": c.talent_id,
                        "talent_name": c.talent_name,
                        "match_score": float(c.match_score),
                        "ranking": c.ranking,
                        "reasoning": c.match_reasoning,
                        "is_shortlisted": c.is_shortlisted
                    }
                    for c in candidates
                ]
            }
            
            all_candidates.extend(candidates)
        
        # Generate report using LangGraph tool
        print(f"📊 Generating casting report for {project.name}...")
        
        report_data = generate_casting_report.invoke({
            "project_name": project.name,
            "script_id": request.script_id,
            "role_matches": role_matches,
            "include_diversity": request.include_diversity_metrics
        })
        
        # Save to database
        report_id = str(uuid.uuid4())
        
        report_record = Report(
            id=report_id,
            project_id=script.project_id,
            report_data=report_data,
            diversity_metrics=report_data.get("diversity_metrics", {})
        )
        db.add(report_record)
        db.commit()
        
        db.close()
        
        return {
            "success": True,
            "report_id": report_id,
            "project_name": project.name,
            "report_data": report_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{report_id}")
async def get_report(report_id: str):
    """
    Get report by ID
    """
    db = SessionLocal()
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Get project name
        project = db.query(Project).filter(Project.id == report.project_id).first()
        
        return {
            "report_id": report.id,
            "project_id": report.project_id,
            "project_name": project.name if project else "Unknown",
            "report_data": report.report_data,
            "diversity_metrics": report.diversity_metrics,
            "generated_at": report.generated_at.isoformat() if report.generated_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.get("/")
async def list_all_reports():
    """
    List all available project reports
    Returns all projects (grouped by script) that have completed talent matching
    Each script is treated as a separate report
    """
    try:
        # Get all projects
        projects_dir = file_storage.projects_dir
        all_reports = []

        for file_path in file_storage._list_files(projects_dir):
            project = file_storage._load_json(file_path)
            if project:
                # Get scripts for this project
                scripts = file_storage.get_scripts_by_project(project["id"])

                # Process each script separately
                for script in scripts:
                    # Count shortlisted candidates for THIS specific script
                    total_shortlisted = 0
                    roles = file_storage.get_roles_by_script(script["id"])

                    for role in roles:
                        candidates = file_storage.get_candidates_by_role(role["id"])
                        shortlisted = [c for c in candidates if c.get("is_shortlisted", False)]
                        total_shortlisted += len(shortlisted)

                    # Only include scripts with shortlisted candidates
                    if total_shortlisted > 0:
                        all_reports.append({
                            "project_id": project["id"],
                            "project_name": project.get("name", "Unknown"),
                            "script_id": script["id"],
                            "script_filename": script.get("filename", "Unknown"),
                            "genre": project.get("genre"),
                            "status": project.get("status"),
                            "total_shortlisted": total_shortlisted,
                            "created_at": script.get("created_at"),  # Use script's created_at
                            "updated_at": project.get("updated_at")
                        })

        # Sort by created_at descending (most recent script first)
        all_reports.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        return {
            "reports": all_reports,
            "total": len(all_reports)
        }

    except Exception as e:
        import traceback
        print(f"❌ Error listing reports: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/video-analysis/{project_id}")
async def get_project_video_analysis(project_id: str):
    """
    Get all video analysis results for a project
    
    Returns aggregated video analysis for all shortlisted candidates
    """
    db = SessionLocal()
    try:
        # Get project
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get all shortlisted candidates for this project
        candidates = db.query(Candidate).join(Role).join(Script).filter(
            Script.project_id == project_id,
            Candidate.is_shortlisted == True
        ).all()
        
        if not candidates:
            return {
                "project_id": project_id,
                "project_name": project.name,
                "total_shortlisted": 0,
                "analyzed": 0,
                "results": []
            }
        
        # Get video analysis for each candidate
        results = []
        analyzed_count = 0
        
        for candidate in candidates:
            # Get latest video audition for this talent across all projects
            # Note: This shows the most recent video for this talent_id regardless of project
            video = db.query(VideoAudition).join(Candidate).filter(
                Candidate.talent_id == candidate.talent_id
            ).order_by(VideoAudition.created_at.desc()).first()
            
            role = db.query(Role).filter(Role.id == candidate.role_id).first()
            
            if video and video.analysis_results:
                analyzed_count += 1
                results.append({
                    "candidate_id": candidate.talent_id,  # Use talent_id for frontend matching
                    "candidate_name": candidate.talent_name,
                    "role_name": role.character_name if role else "Unknown",
                    "role_id": str(candidate.role_id),
                    "match_score": float(candidate.match_score),
                    "overall_score": float(video.overall_score),
                    "recommendation": video.recommendation,
                    "analysis": video.analysis_results,
                    "analyzed_at": video.created_at.isoformat() if video.created_at else None
                })
            else:
                # Include candidates without video analysis
                results.append({
                    "candidate_id": candidate.talent_id,  # Use talent_id for frontend matching
                    "candidate_name": candidate.talent_name,
                    "role_name": role.character_name if role else "Unknown",
                    "role_id": str(candidate.role_id),
                    "match_score": float(candidate.match_score),
                    "overall_score": None,
                    "recommendation": "No video analysis available",
                    "analysis": None,
                    "analyzed_at": None
                })
        
        # Sort by overall score (analyzed first, then by score)
        results.sort(
            key=lambda x: (x["overall_score"] is not None, x["overall_score"] or 0),
            reverse=True
        )
        
        return {
            "project_id": project_id,
            "project_name": project.name,
            "total_shortlisted": len(candidates),
            "analyzed": analyzed_count,
            "pending_analysis": len(candidates) - analyzed_count,
            "results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error fetching video analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.get("/candidate-video/{candidate_id}")
async def get_candidate_video_analysis(candidate_id: str):
    """
    Get detailed video analysis for a specific candidate
    """
    db = SessionLocal()
    try:
        # Get candidate
        candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        # Get video audition
        video = db.query(VideoAudition).filter(
            VideoAudition.candidate_id == candidate_id
        ).order_by(VideoAudition.created_at.desc()).first()
        
        if not video:
            return {
                "candidate_id": candidate_id,
                "candidate_name": candidate.talent_name,
                "has_video": False,
                "message": "No video analysis available"
            }
        
        # Get role details
        role = db.query(Role).filter(Role.id == candidate.role_id).first()
        
        return {
            "candidate_id": str(candidate.id),
            "candidate_name": candidate.talent_name,
            "role_name": role.character_name if role else "Unknown",
            "role_id": str(candidate.role_id),
            "has_video": True,
            "match_score": float(candidate.match_score),
            "overall_score": float(video.overall_score),
            "recommendation": video.recommendation,
            "analysis": video.analysis_results,
            "analyzed_at": video.created_at.isoformat() if video.created_at else None,
            "video_filename": video.filename
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.get("/project-complete/{project_id}")
async def get_complete_project_report(project_id: str):
    """
    Get complete project report including script, roles, candidates, and video analysis
    Uses file storage for all data retrieval

    Args:
        project_id: ID of the project

    Returns:
        Complete project data with all related information
    """
    try:
        # Get project
        project = file_storage.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        # Get script for this project
        scripts = file_storage.get_scripts_by_project(project_id)
        if not scripts or len(scripts) == 0:
            raise HTTPException(status_code=404, detail="No script found for this project")

        # Use the most recent script
        script = scripts[0]

        # Get all roles for this script
        roles = file_storage.get_roles_by_script(script["id"])

        roles_data = []
        total_candidates = 0
        total_shortlisted = 0
        total_analyzed = 0

        for role in roles:
            # Get all candidates for this role
            candidates = file_storage.get_candidates_by_role(role["id"])
            total_candidates += len(candidates)

            candidates_data = []
            for candidate in candidates:
                if candidate.get("is_shortlisted", False):
                    total_shortlisted += 1

                # Get video analysis for this candidate - filter by script_id to avoid cross-script contamination
                candidate_videos = file_storage.get_videos_by_candidate(candidate.get("id"))
                video = None
                # Find the video that matches this script
                for v in candidate_videos:
                    if v.get("script_id") == script.get("id"):
                        video = v
                        break

                video_data = None
                if video:
                    total_analyzed += 1
                    video_data = {
                        "id": video.get("id"),
                        "filename": video.get("filename"),
                        "file_path": video.get("file_path"),
                        "overall_score": float(video.get("overall_score", 0)) if video.get("overall_score") else None,
                        "recommendation": video.get("recommendation"),
                        "analysis_results": video.get("analysis_results"),
                        "analyzed_at": video.get("created_at")
                    }

                candidates_data.append({
                    "id": candidate.get("id"),
                    "talent_id": candidate.get("talent_id"),
                    "talent_name": candidate.get("talent_name"),
                    "match_score": float(candidate.get("match_score", 0)) if candidate.get("match_score") else None,
                    "ranking": int(candidate.get("ranking", 0)) if candidate.get("ranking") else None,
                    "match_reasoning": candidate.get("match_reasoning"),
                    "is_shortlisted": candidate.get("is_shortlisted", False),
                    "profile_data": candidate.get("profile_data"),
                    "video_analysis": video_data,
                    "created_at": candidate.get("created_at")
                })

            # Sort candidates by ranking
            candidates_data.sort(key=lambda x: x["ranking"] if x["ranking"] is not None else 999)

            roles_data.append({
                "id": role.get("id"),
                "character_name": role.get("character_name"),
                "importance": role.get("importance"),
                "requirements": role.get("requirements"),
                "candidates": candidates_data,
                "total_candidates": len(candidates_data),
                "shortlisted_count": sum(1 for c in candidates_data if c["is_shortlisted"]),
                "analyzed_count": sum(1 for c in candidates_data if c["video_analysis"] is not None)
            })

        return {
            "project": {
                "id": project.get("id"),
                "name": project.get("name"),
                "genre": project.get("genre"),
                "status": project.get("status"),
                "created_at": project.get("created_at"),
                "updated_at": project.get("updated_at")
            },
            "script": {
                "id": script.get("id"),
                "filename": script.get("filename"),
                "content": script.get("content"),  # Include script content for the reports page
                "analysis_data": script.get("analysis_data"),
                "created_at": script.get("created_at")
            },
            "roles": roles_data,
            "summary": {
                "total_roles": len(roles_data),
                "total_candidates": total_candidates,
                "total_shortlisted": total_shortlisted,
                "total_analyzed": total_analyzed,
                "completion_rate": round((total_analyzed / total_shortlisted * 100), 2) if total_shortlisted > 0 else 0
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"❌ Error fetching project report: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

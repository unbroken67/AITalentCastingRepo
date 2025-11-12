"""
Dashboard Router
Provides statistics and analytics
"""

from fastapi import APIRouter, HTTPException
from sqlalchemy import func
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.connection import SessionLocal
from database.models import Project, Script, Role, Candidate, VideoAudition
from database.chroma_client import chroma_client
import json

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats():
    """
    Get comprehensive dashboard statistics
    
    Returns:
        - Total projects, scripts, roles, candidates
        - Diversity metrics
        - Recent activity
    """
    try:
        db = SessionLocal()
        
        # Count totals
        total_projects = db.query(Project).count()
        total_scripts = db.query(Script).count()
        total_roles = db.query(Role).count()
        total_candidates = db.query(Candidate).count()
        total_auditions = db.query(VideoAudition).count()
        shortlisted = db.query(Candidate).filter(Candidate.is_shortlisted == True).count()
        
        # Get talent database size from ChromaDB
        try:
            collection = chroma_client.collection
            total_talent = collection.count()
        except:
            total_talent = 0
        
        # Calculate diversity metrics
        diversity_metrics = calculate_diversity_metrics(db)
        
        # Get recent projects
        recent_projects = db.query(Project).order_by(
            Project.created_at.desc()
        ).limit(5).all()
        
        db.close()
        
        return {
            "success": True,
            "totals": {
                "projects": total_projects,
                "scripts": total_scripts,
                "roles": total_roles,
                "candidates": total_candidates,
                "auditions": total_auditions,
                "shortlisted": shortlisted,
                "talent_database": total_talent
            },
            "diversity_metrics": diversity_metrics,
            "recent_projects": [
                {
                    "id": p.id,
                    "name": p.name,
                    "genre": p.genre,
                    "status": p.status,
                    "created_at": p.created_at.isoformat() if p.created_at else None
                }
                for p in recent_projects
            ]
        }
        
    except Exception as e:
        print(f"❌ Error fetching dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def calculate_diversity_metrics(db):
    """
    Calculate diversity statistics from ChromaDB talent profiles
    """
    try:
        collection = chroma_client.collection
        
        # Get all metadata
        results = collection.get(
            include=['metadatas']
        )
        
        if not results or not results['metadatas']:
            return {
                "gender_distribution": {},
                "ethnicity_distribution": {},
                "age_distribution": {},
                "total_talent": 0
            }
        
        gender_counts = {}
        ethnicity_counts = {}
        age_ranges = {"18-25": 0, "26-35": 0, "36-45": 0, "46-55": 0, "56+": 0}
        
        for metadata in results['metadatas']:
            try:
                profile = json.loads(metadata.get('profile_json', '{}'))
                demographics = profile.get('demographics', {})
                
                # Count gender
                gender = demographics.get('gender', 'Unknown')
                gender_counts[gender] = gender_counts.get(gender, 0) + 1
                
                # Count ethnicity
                ethnicity = demographics.get('ethnicity', 'Unknown')
                ethnicity_counts[ethnicity] = ethnicity_counts.get(ethnicity, 0) + 1
                
                # Count age ranges
                age = demographics.get('age', 0)
                if 18 <= age <= 25:
                    age_ranges["18-25"] += 1
                elif 26 <= age <= 35:
                    age_ranges["26-35"] += 1
                elif 36 <= age <= 45:
                    age_ranges["36-45"] += 1
                elif 46 <= age <= 55:
                    age_ranges["46-55"] += 1
                elif age > 55:
                    age_ranges["56+"] += 1
                    
            except Exception as e:
                continue
        
        return {
            "gender_distribution": gender_counts,
            "ethnicity_distribution": ethnicity_counts,
            "age_distribution": age_ranges,
            "total_talent": len(results['metadatas'])
        }
        
    except Exception as e:
        print(f"⚠️ Error calculating diversity metrics: {e}")
        return {
            "gender_distribution": {},
            "ethnicity_distribution": {},
            "age_distribution": {},
            "total_talent": 0
        }


@router.get("/projects/{project_id}/stats")
async def get_project_stats(project_id: str):
    """
    Get statistics for a specific project
    """
    try:
        db = SessionLocal()
        
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get scripts for project
        scripts = db.query(Script).filter(Script.project_id == project_id).all()
        script_ids = [s.id for s in scripts]
        
        # Get roles
        roles = db.query(Role).filter(Role.script_id.in_(script_ids)).all()
        role_ids = [r.id for r in roles]
        
        # Get candidates
        candidates = db.query(Candidate).filter(Candidate.role_id.in_(role_ids)).all()
        
        # Calculate stats
        total_roles = len(roles)
        total_candidates = len(candidates)
        shortlisted = sum(1 for c in candidates if c.is_shortlisted)
        
        # Average match score
        if candidates:
            avg_match_score = sum(float(c.match_score) for c in candidates) / len(candidates)
        else:
            avg_match_score = 0
        
        # Role breakdown
        role_breakdown = {}
        for role in roles:
            role_candidates = [c for c in candidates if c.role_id == role.id]
            role_breakdown[role.character_name] = {
                "importance": role.importance,
                "total_candidates": len(role_candidates),
                "shortlisted": sum(1 for c in role_candidates if c.is_shortlisted)
            }
        
        db.close()
        
        return {
            "project_id": project_id,
            "project_name": project.name,
            "genre": project.genre,
            "stats": {
                "total_roles": total_roles,
                "total_candidates": total_candidates,
                "shortlisted": shortlisted,
                "average_match_score": round(avg_match_score, 2)
            },
            "role_breakdown": role_breakdown
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Annotated
import operator
import os
import sys

# Add paths
talent_casting_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
database_dir = os.path.join(talent_casting_dir, 'database')
sys.path.insert(0, talent_casting_dir)
sys.path.insert(0, database_dir)

from agent.tools.script_analyzer import analyze_script, generate_role_embedding
from agent.tools.talent_matcher import match_talent_to_role
from agent.tools.video_analyzer import analyze_audition_video
from agent.tools.report_generator import generate_casting_report

# Import database connections
from connection import SessionLocal
from models import Project, Script, Role, Candidate, VideoAudition, Report
import json
from datetime import datetime
import uuid


# Define State
class CastingState(TypedDict):
    """State for the casting workflow"""
    script_text: str
    script_id: str
    project_name: str
    project_info: Dict
    roles: List[Dict]
    role_embeddings: List
    matched_candidates: Annotated[List[Dict], operator.add]
    video_analyses: Annotated[List[Dict], operator.add]
    final_report: Dict
    postgres_saved: bool
    error: str


# Define Workflow Nodes

def analyze_script_node(state: CastingState) -> Dict:
    """
    Node 1: Analyze script and extract character requirements
    """
    print("\n🎬 Step 1: Analyzing Script...")
    
    script_text = state.get("script_text", "")
    
    try:
        # Analyze script
        analysis_result = analyze_script.invoke({"script_text": script_text})
        
        # Generate embeddings for each role
        roles = analysis_result.get("roles", [])
        role_embeddings = []
        
        for role in roles:
            embedding = generate_role_embedding(role)
            role_embeddings.append(embedding)
        
        print(f"✅ Extracted {len(roles)} roles from script")
        
        return {
            "project_info": {
                "title": analysis_result.get("project_title", "Unknown"),
                "genre": analysis_result.get("genre", "Unknown"),
                "summary": analysis_result.get("summary", "")
            },
            "roles": roles,
            "role_embeddings": role_embeddings
        }
    except Exception as e:
        print(f"❌ Error analyzing script: {e}")
        return {"error": str(e)}


def match_talent_node(state: CastingState) -> Dict:
    """
    Node 2: Match talent to each role
    """
    print("\n🎯 Step 2: Matching Talent to Roles...")
    
    roles = state.get("roles", [])
    role_embeddings = state.get("role_embeddings", [])
    
    matched_candidates = []
    
    try:
        for role, embedding in zip(roles, role_embeddings):
            print(f"  Matching candidates for {role.get('character_name')}...")
            
            candidates = match_talent_to_role.invoke({
                "role": role,
                "role_embedding": embedding,
                "top_k": 20
            })
            
            matched_candidates.append({
                "role": role,
                "candidates": candidates
            })
            
            print(f"  ✅ Found {len(candidates)} matches")
        
        return {"matched_candidates": matched_candidates}
    except Exception as e:
        print(f"❌ Error matching talent: {e}")
        return {"error": str(e)}


def analyze_videos_node(state: CastingState) -> Dict:
    """
    Node 3: Analyze audition videos (simulated for demo)
    """
    print("\n🎥 Step 3: Analyzing Audition Videos...")
    
    matched_candidates = state.get("matched_candidates", [])
    video_analyses = []
    
    try:
        # For demo, analyze top candidate for each role
        for role_match in matched_candidates[:3]:  # Limit to first 3 roles for demo
            role = role_match.get("role", {})
            candidates = role_match.get("candidates", [])
            
            if candidates:
                top_candidate = candidates[0]
                print(f"  Analyzing video for {top_candidate.get('talent_name')}...")
                
                analysis = analyze_audition_video.invoke({
                    "candidate_id": top_candidate.get("talent_id"),
                    "role_name": role.get("character_name"),
                    "video_path": None  # Simulated
                })
                
                video_analyses.append(analysis)
                print(f"  ✅ Overall score: {analysis.get('overall_score')}/10")
        
        return {"video_analyses": video_analyses}
    except Exception as e:
        print(f"❌ Error analyzing videos: {e}")
        return {"error": str(e)}


def generate_report_node(state: CastingState) -> Dict:
    """
    Node 4: Generate final casting report
    """
    print("\n📊 Step 4: Generating Casting Report...")
    
    project_info = state.get("project_info", {})
    matched_candidates = state.get("matched_candidates", [])
    video_analyses = state.get("video_analyses", [])
    
    try:
        report = generate_casting_report.invoke({
            "project_info": project_info,
            "roles_with_matches": matched_candidates,
            "video_analyses": video_analyses
        })
        
        print(f"✅ Report generated: {report.get('report_id')}")
        print(f"   Total roles: {report.get('summary', {}).get('total_roles')}")
        print(f"   Diversity score: {report.get('insights', {}).get('diversity_score')}")
        
        return {"final_report": report}
    except Exception as e:
        print(f"❌ Error generating report: {e}")
        return {"error": str(e)}


def save_to_postgres_node(state: CastingState) -> Dict:
    """
    Node 5: Save results to PostgreSQL
    """
    print("\n💾 Step 5: Saving to Database...")
    
    db = SessionLocal()
    
    try:
        # Create project
        project = Project(
            name=state.get("project_name", "Untitled Project"),
            genre=state.get("project_info", {}).get("genre"),
            status="active"
        )
        db.add(project)
        db.flush()
        
        # Create script
        script = Script(
            project_id=project.id,
            filename="uploaded_script.txt",
            content_text=state.get("script_text", "")[:1000],  # Truncate for storage
            analysis_data=state.get("project_info", {})
        )
        db.add(script)
        db.flush()
        
        # Create roles and candidates
        for role_match in state.get("matched_candidates", []):
            role_data = role_match.get("role", {})
            
            role = Role(
                script_id=script.id,
                character_name=role_data.get("character_name"),
                importance=role_data.get("importance"),
                requirements=role_data
            )
            db.add(role)
            db.flush()
            
            # Add top candidates
            for idx, candidate_data in enumerate(role_match.get("candidates", [])[:5]):
                candidate = Candidate(
                    role_id=role.id,
                    talent_id=candidate_data.get("talent_id"),
                    talent_name=candidate_data.get("talent_name"),
                    match_score=candidate_data.get("match_score"),
                    ranking=idx + 1,
                    match_reasoning=candidate_data.get("reasoning"),
                    is_shortlisted=(idx == 0)  # Top candidate is shortlisted
                )
                db.add(candidate)
        
        # Save report
        final_report = state.get("final_report", {})
        if final_report:
            report = Report(
                project_id=project.id,
                report_data=final_report,
                diversity_metrics=final_report.get("diversity_metrics", {})
            )
            db.add(report)
        
        db.commit()
        print(f"✅ Saved project: {project.id}")
        
        return {
            "postgres_saved": True,
            "script_id": str(script.id)
        }
    except Exception as e:
        db.rollback()
        print(f"❌ Error saving to database: {e}")
        return {"error": str(e)}
    finally:
        db.close()


# Build the Workflow Graph

def create_casting_workflow():
    """
    Create and compile the LangGraph workflow
    """
    workflow = StateGraph(CastingState)
    
    # Add nodes
    workflow.add_node("analyze_script", analyze_script_node)
    workflow.add_node("match_talent", match_talent_node)
    workflow.add_node("analyze_videos", analyze_videos_node)
    workflow.add_node("generate_report", generate_report_node)
    workflow.add_node("save_to_postgres", save_to_postgres_node)
    
    # Define edges (workflow flow)
    workflow.set_entry_point("analyze_script")
    workflow.add_edge("analyze_script", "match_talent")
    workflow.add_edge("match_talent", "analyze_videos")
    workflow.add_edge("analyze_videos", "generate_report")
    workflow.add_edge("generate_report", "save_to_postgres")
    workflow.add_edge("save_to_postgres", END)
    
    # Compile the workflow
    app = workflow.compile()
    
    return app


# Helper function to run the workflow

def run_casting_agent(script_text: str, project_name: str = "Demo Project"):
    """
    Run the complete casting workflow
    
    Args:
        script_text: The casting script content
        project_name: Name of the project
    
    Returns:
        Final state with complete results
    """
    print("\n" + "="*60)
    print("🎭 TALENT CASTING AGENT - LANGGRAPH WORKFLOW")
    print("="*60)
    
    # Create workflow
    app = create_casting_workflow()
    
    # Initial state
    initial_state = {
        "script_text": script_text,
        "script_id": str(uuid.uuid4()),
        "project_name": project_name,
        "matched_candidates": [],
        "video_analyses": [],
        "postgres_saved": False
    }
    
    # Run workflow
    result = app.invoke(initial_state)
    
    print("\n" + "="*60)
    print("✨ WORKFLOW COMPLETE!")
    print("="*60)
    
    return result
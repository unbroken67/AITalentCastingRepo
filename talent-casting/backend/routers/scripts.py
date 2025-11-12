"""
Script Analysis Router
Handles script upload, analysis, and role extraction
Uses file-based storage instead of PostgreSQL
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import shutil
import os
import sys
import uuid
from datetime import datetime
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agent.tools.script_analyzer import analyze_script, generate_role_embedding, generate_role_embeddings_multivector
from database.file_storage import file_storage

router = APIRouter()


@router.post("/analyze")
async def analyze_script_endpoint(
    file: UploadFile = File(...),
    project_name: str = Form(...),
    use_multivector: bool = Form(True)  # New: enable multi-vector embeddings
):
    """
    Upload and analyze a casting script

    Args:
        file: Script file (PDF, DOCX, or TXT)
        project_name: Name of the project
        use_multivector: Generate multi-vector embeddings (default True)

    Returns:
        - script_id: Unique identifier for the script
        - roles: List of extracted character roles
        - analysis_summary: Overview of the script
    """
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.txt']
        file_ext = os.path.splitext(file.filename)[1].lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. Use PDF, DOCX, or TXT."
            )

        # Generate unique IDs
        script_id = str(uuid.uuid4())

        # Generate unique filename using timestamp
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        original_ext = os.path.splitext(file.filename)[1]
        unique_filename = f"{project_name}_{timestamp}{original_ext}"

        # Save uploaded file
        upload_dir = f"./data/scripts/{script_id}"
        os.makedirs(upload_dir, exist_ok=True)

        file_path = os.path.join(upload_dir, unique_filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Read script content
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            script_text = f.read()

        # Analyze script with LangGraph tool
        print(f"📝 Analyzing script: {file.filename}...")
        analysis = analyze_script.invoke({"script_text": script_text})

        roles_data = analysis.get("roles", [])
        genre = analysis.get("genre", "Unknown")

        # Generate embeddings for each role
        if use_multivector:
            print(f"🔮 Generating MULTI-VECTOR embeddings for {len(roles_data)} roles...")
            for role in roles_data:
                role_embeddings = generate_role_embeddings_multivector(role)
                role["embeddings"] = role_embeddings  # Store multi-vector embeddings
                # Also generate single embedding for backward compatibility
                role_embedding = generate_role_embedding(role)
                role["embedding"] = role_embedding
        else:
            print(f"🔮 Generating single-vector embeddings for {len(roles_data)} roles...")
            for role in roles_data:
                role_embedding = generate_role_embedding(role)
                role["embedding"] = role_embedding  # Store for matching

        # Save to file-based storage
        try:
            # Check if project with this name already exists
            existing_project = file_storage.get_project_by_name(project_name)

            if existing_project:
                # Project exists, use its ID
                project_id = existing_project["id"]
                print(f"📋 Using existing project: {project_name} ({project_id})")
            else:
                # Create new project
                project_id = str(uuid.uuid4())
                project_data = {
                    "id": project_id,
                    "name": project_name,
                    "genre": genre,
                    "status": "active",
                    "created_at": datetime.utcnow().isoformat()
                }
                file_storage.create_project(project_data)
                print(f"🆕 Created new project: {project_name} ({project_id})")

            # Create script record
            script_data = {
                "id": script_id,
                "project_id": project_id,
                "filename": unique_filename,
                "content_text": script_text[:5000],  # Store first 5000 chars
                "full_content": script_text,  # Store full content
                "analysis_data": analysis,
                "created_at": datetime.utcnow().isoformat()
            }
            file_storage.create_script(script_data)
            print(f"📄 Script saved as: {unique_filename}")

            # Create role records
            for role_data in roles_data:
                role_record = {
                    "id": str(uuid.uuid4()),
                    "script_id": script_id,
                    "character_name": role_data.get("character_name", "Unknown"),
                    "importance": role_data.get("importance", "supporting"),
                    "requirements": role_data,
                    "created_at": datetime.utcnow().isoformat()
                }
                file_storage.create_role(role_record)

            print(f"✅ Saved to file storage: {project_name}")

        except Exception as storage_error:
            print(f"⚠️ Storage error: {storage_error}")
            raise HTTPException(status_code=500, detail=f"Storage error: {str(storage_error)}")

        return {
            "success": True,
            "script_id": script_id,
            "project_id": project_id,
            "project_name": project_name,
            "filename": unique_filename,
            "original_filename": file.filename,
            "genre": genre,
            "roles": roles_data,
            "total_roles": len(roles_data),
            "analysis_summary": f"Extracted {len(roles_data)} roles from {genre} script",
            "script_content": script_text  # Include full script content for display
        }

    except Exception as e:
        print(f"❌ Error analyzing script: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{script_id}")
async def get_script(script_id: str):
    """
    Get script details by ID
    """
    try:
        script = file_storage.get_script(script_id)

        if not script:
            raise HTTPException(status_code=404, detail="Script not found")

        # Get associated roles
        roles = file_storage.get_roles_by_script(script_id)

        return {
            "script_id": script["id"],
            "project_id": script.get("project_id"),
            "filename": script.get("filename"),
            "script_content": script.get("full_content", script.get("content_text")),
            "analysis_data": script.get("analysis_data"),
            "roles": [
                {
                    "id": role["id"],
                    "character_name": role.get("character_name"),
                    "importance": role.get("importance"),
                    "requirements": role.get("requirements")
                }
                for role in roles
            ],
            "created_at": script.get("created_at")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_scripts(skip: int = 0, limit: int = 100):
    """
    List all scripts with pagination, ordered by most recent first
    """
    try:
        scripts, total = file_storage.list_scripts(skip=skip, limit=limit)

        return {
            "scripts": [
                {
                    "script_id": s["id"],
                    "project_id": s.get("project_id"),
                    "filename": s.get("filename"),
                    "created_at": s.get("created_at")
                }
                for s in scripts
            ],
            "total": total,
            "skip": skip,
            "limit": limit
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

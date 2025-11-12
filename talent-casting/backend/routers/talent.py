"""
Talent Matching Router
Handles talent search, matching, and candidate management
Uses ChromaDB and file storage instead of PostgreSQL
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional, Dict
import sys
import os
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agent.tools.talent_matcher import match_talent_to_role, match_talent_to_role_multivector
from database.chroma_client import chroma_client
from database.file_storage import file_storage
import json

router = APIRouter()


class MatchRequest(BaseModel):
    """Request model for talent matching"""
    script_id: str
    role_ids: Optional[List[str]] = None
    top_k: int = 20
    use_llm_ranking: bool = True
    use_multivector: bool = True  # New: enable multi-vector matching


@router.post("/match")
async def match_talent(request: MatchRequest):
    """
    Match talent to roles in a script

    Args:
        script_id: ID of the analyzed script
        role_ids: Specific roles to match (optional, matches all if not provided)
        top_k: Number of candidates to retrieve (default 20)
        use_llm_ranking: Use LLM for quality evaluation (default True)
        use_multivector: Use multi-vector embeddings with hard filters (default True)

    Returns:
        Matched candidates for each role with scores and reasoning
    """
    try:
        # Get roles from file storage
        all_roles = file_storage.get_roles_by_script(request.script_id)

        if request.role_ids:
            roles = [r for r in all_roles if r["id"] in request.role_ids]
        else:
            roles = all_roles

        if not roles:
            raise HTTPException(status_code=404, detail="No roles found for script")

        print(f"🎯 Matching talent for {len(roles)} role(s) using {'MULTI-VECTOR' if request.use_multivector else 'SINGLE-VECTOR'}...")

        matches = []

        for role in roles:
            role_data = role.get("requirements", {})

            # Use multi-vector or single-vector based on request
            if request.use_multivector:
                # Multi-vector approach with hard filters
                role_embeddings = role_data.get("embeddings", {})

                if not role_embeddings or not all(k in role_embeddings for k in ['skills', 'demographics', 'physical', 'experience']):
                    print(f"⚠️ No multi-vector embeddings for role {role.get('character_name')}, falling back to single-vector...")
                    # Fallback to single-vector
                    role_embedding = role_data.get("embedding", [])
                    if not role_embedding:
                        print(f"⚠️ No embedding at all for role {role.get('character_name')}, skipping...")
                        continue

                    candidates = match_talent_to_role.invoke({
                        "role": role_data,
                        "role_embedding": role_embedding,
                        "top_k": request.top_k,
                        "use_llm_ranking": request.use_llm_ranking
                    })
                else:
                    # Use multi-vector matching
                    candidates = match_talent_to_role_multivector.invoke({
                        "role": role_data,
                        "role_embeddings": role_embeddings,
                        "top_k": request.top_k,
                        "use_llm_ranking": request.use_llm_ranking
                    })
            else:
                # Single-vector approach (legacy)
                role_embedding = role_data.get("embedding", [])

                if not role_embedding:
                    print(f"⚠️ No embedding for role {role.get('character_name')}, skipping...")
                    continue

                candidates = match_talent_to_role.invoke({
                    "role": role_data,
                    "role_embedding": role_embedding,
                    "top_k": request.top_k,
                    "use_llm_ranking": request.use_llm_ranking
                })

            # Save candidates to file storage
            for rank, candidate in enumerate(candidates[:10], 1):
                candidate_record = {
                    "id": str(uuid.uuid4()),
                    "role_id": role["id"],
                    "talent_id": candidate.get("talent_id"),
                    "talent_name": candidate.get("talent_name"),
                    "match_score": float(candidate.get("match_score", 0)),
                    "ranking": rank,
                    "match_reasoning": candidate.get("reasoning", ""),
                    "is_shortlisted": False,
                    "profile_data": candidate.get("profile", {}),
                    "created_at": datetime.utcnow().isoformat()
                }
                file_storage.create_candidate(candidate_record)

            matches.append({
                "role_id": role["id"],
                "role_name": role.get("character_name"),
                "importance": role.get("importance"),
                "candidates": candidates[:10]
            })

        return {
            "success": True,
            "script_id": request.script_id,
            "total_roles": len(matches),
            "matches": matches
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error matching talent: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_talent(
    query: str = Query(..., description="Search query for talent"),
    skills: Optional[str] = Query(None, description="Comma-separated skills"),
    age_min: Optional[int] = Query(None, ge=18, le=100),
    age_max: Optional[int] = Query(None, ge=18, le=100),
    gender: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100)
):
    """
    Search talent database with filters

    Returns matching talent profiles
    """
    try:
        # Build search query
        search_text = query

        if skills:
            search_text += f" {skills}"

        # Generate embedding for search query
        from agent.utils.llm_client import llm_client
        embedding_model = llm_client.get_embeddings()
        query_embedding = embedding_model.embed_query(search_text)

        # Search ChromaDB
        results = chroma_client.search_talent(
            query_embedding=query_embedding,
            n_results=limit
        )

        if not results or not results['ids'] or len(results['ids'][0]) == 0:
            return {
                "success": True,
                "candidates": [],
                "total": 0
            }

        # Parse and filter results
        candidates = []

        for i, (talent_id, metadata, distance) in enumerate(zip(
            results['ids'][0],
            results['metadatas'][0],
            results['distances'][0] if 'distances' in results else [0] * len(results['ids'][0])
        )):
            profile = json.loads(metadata.get('profile_json', '{}'))

            # Apply filters
            if age_min and profile.get('demographics', {}).get('age', 0) < age_min:
                continue

            if age_max and profile.get('demographics', {}).get('age', 100) > age_max:
                continue

            if gender and profile.get('demographics', {}).get('gender', '').lower() != gender.lower():
                continue

            candidates.append({
                "talent_id": talent_id,
                "name": profile.get('name'),
                "demographics": profile.get('demographics'),
                "skills": profile.get('skills', []),
                "experience": profile.get('experience', {}),
                "physical_attributes": profile.get('physical_attributes', {}),
                "similarity_score": round(1 / (1 + distance), 2)
            })

        return {
            "success": True,
            "candidates": candidates,
            "total": len(candidates),
            "query": query
        }

    except Exception as e:
        print(f"❌ Error searching talent: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{role_id}/candidates")
async def get_role_candidates(role_id: str):
    """
    Get all matched candidates for a specific role
    """
    try:
        candidates = file_storage.get_candidates_by_role(role_id)

        if not candidates:
            return {
                "role_id": role_id,
                "candidates": [],
                "total": 0
            }

        # Sort by ranking
        candidates.sort(key=lambda x: x.get("ranking", 999))

        return {
            "role_id": role_id,
            "candidates": [
                {
                    "candidate_id": c["id"],
                    "talent_id": c.get("talent_id"),
                    "talent_name": c.get("talent_name"),
                    "match_score": float(c.get("match_score", 0)),
                    "ranking": c.get("ranking"),
                    "reasoning": c.get("match_reasoning", ""),
                    "is_shortlisted": c.get("is_shortlisted", False),
                    "profile_data": c.get("profile_data", {})
                }
                for c in candidates
            ],
            "total": len(candidates)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{candidate_id}/shortlist")
async def toggle_shortlist(candidate_id: str, shortlisted: bool):
    """
    Toggle shortlist status for a candidate
    """
    try:
        candidate = file_storage.get_candidate(candidate_id)

        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")

        # Update shortlist status
        candidate["is_shortlisted"] = shortlisted
        candidate["updated_at"] = datetime.utcnow().isoformat()

        # Save back
        file_storage.create_candidate(candidate)  # Overwrites existing

        return {
            "success": True,
            "candidate_id": candidate_id,
            "is_shortlisted": shortlisted
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class ShortlistRequest(BaseModel):
    """Request model for shortlisting by talent_id"""
    is_shortlisted: bool


@router.patch("/candidates/{talent_id}/shortlist")
async def toggle_shortlist_by_talent_id(talent_id: str, request: ShortlistRequest):
    """
    Toggle shortlist status for a candidate by talent_id
    Updates all candidate records for this talent
    """
    try:
        # Get all candidates for this talent
        all_candidates = []
        from pathlib import Path
        candidates_dir = Path(file_storage.candidates_dir)

        for file_path in candidates_dir.glob("*.json"):
            candidate = file_storage._load_json(file_path)
            if candidate and candidate.get("talent_id") == talent_id:
                all_candidates.append(candidate)

        if not all_candidates:
            raise HTTPException(status_code=404, detail="No candidates found for talent ID")

        # Update all candidates
        for candidate in all_candidates:
            candidate["is_shortlisted"] = request.is_shortlisted
            candidate["updated_at"] = datetime.utcnow().isoformat()
            file_storage.create_candidate(candidate)  # Overwrites existing

        return {
            "success": True,
            "talent_id": talent_id,
            "is_shortlisted": request.is_shortlisted,
            "updated_count": len(all_candidates)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

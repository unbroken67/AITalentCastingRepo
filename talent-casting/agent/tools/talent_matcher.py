from langchain_core.tools import tool
from typing import Dict, List, Optional
import json
import os
import sys

# Add paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from database.chroma_client import chroma_client
from agent.utils.llm_client import llm_client

@tool
def match_talent_to_role_multivector(role: Dict, role_embeddings: Dict[str, List[float]], top_k: int = 20, use_llm_ranking: bool = True) -> List[Dict]:
    """
    Find best talent matches using multi-vector embeddings and hard filters.
    
    Args:
        role: Role requirements dictionary
        role_embeddings: Dict with 'skills', 'demographics', 'physical', 'experience' embeddings
        top_k: Number of candidates to retrieve from vector search
        use_llm_ranking: Whether to use LLM for detailed evaluation
    
    Returns:
        List of matched candidates with scores and reasoning
    """
    print(f"    🔍 Multi-vector search for {role.get('character_name')}...")
    
    # Extract hard filters from role
    age_range = None
    gender = None
    
    demographics = role.get('demographics', {})
    age_range_str = demographics.get('age_range', '')
    
    # Parse age range (e.g., "25-35" or "30+")
    if age_range_str and age_range_str != 'any':
        try:
            if '-' in age_range_str:
                min_age, max_age = map(int, age_range_str.split('-'))
                age_range = (min_age, max_age)
            elif '+' in age_range_str:
                min_age = int(age_range_str.replace('+', ''))
                age_range = (min_age, 100)
        except:
            print(f"    ⚠️  Could not parse age range: {age_range_str}")
    
    # Parse gender (case-insensitive matching)
    gender_str = demographics.get('gender', 'any')
    if gender_str and gender_str.lower() not in ['any', 'open', 'unknown']:
        gender = gender_str
    
    print(f"    🎯 Hard filters: Age={age_range}, Gender={gender}")
    
    # Step 1: Multi-vector search with hard filters
    candidates_data = chroma_client.search_talent_multivector(
        role_embeddings=role_embeddings,
        n_results=50,  # Get more candidates initially
        age_range=age_range,
        gender=gender,
        weights={
            'skills': 0.40,
            'demographics': 0.20,
            'physical': 0.20,
            'experience': 0.20
        }
    )
    
    if not candidates_data:
        print(f"    ⚠️  No candidates found matching filters")
        return []
    
    print(f"    ✅ Found {len(candidates_data)} candidates from multi-vector search")
    
    # Step 2: Build candidate list with scores
    candidates = []
    
    for candidate_data in candidates_data[:top_k]:
        metadata = candidate_data['metadata']
        profile = json.loads(metadata.get('profile_json', '{}'))
        total_score = candidate_data['total_score']
        
        # Diversity boost
        if is_underrepresented(profile):
            total_score += 0.05
        
        # Experience boost
        years_exp = profile.get('experience', {}).get('years', 0)
        if years_exp > 5:
            total_score += 0.02
        
        candidates.append({
            "talent_id": candidate_data['id'],
            "talent_name": profile.get('name', 'Unknown'),
            "profile": profile,
            "match_score": round(total_score, 2),
            "similarity_score": round(total_score, 2),
            "category_scores": candidate_data['scores'],
            "llm_score": None,
            "reasoning": f"Multi-vector match (Skills: {candidate_data['scores'].get('skills', 0):.2f}, Physical: {candidate_data['scores'].get('physical', 0):.2f})",
            "is_overlooked": is_overlooked_talent(profile, total_score)
        })
    
    # Sort by score
    candidates.sort(key=lambda x: x['match_score'], reverse=True)
    
    # Step 3: LLM-based detailed evaluation for top candidates
    if use_llm_ranking and candidates:
        print(f"    🤖 Running LLM evaluation for top 10 candidates...")
        llm = llm_client.get_flash_llm(temperature=0.5)
        
        top_candidates = candidates[:min(10, len(candidates))]
        evaluations = evaluate_candidates_batch(llm, role, top_candidates)
        
        # Update candidates with LLM results
        for candidate, evaluation in zip(top_candidates, evaluations):
            candidate['llm_score'] = evaluation['score']
            candidate['reasoning'] = evaluation['reasoning']
            
            # Recalculate final score with LLM input
            similarity_score = candidate['similarity_score']
            final_score = (similarity_score * 0.6) + (evaluation['score'] * 0.04)
            
            if is_underrepresented(candidate['profile']):
                final_score += 0.05
            
            candidate['match_score'] = round(final_score, 2)
        
        # Re-sort after LLM evaluation
        candidates.sort(key=lambda x: x['match_score'], reverse=True)
        print(f"    ✅ LLM evaluation complete")
    
    return candidates[:10]


@tool
def match_talent_to_role(role: Dict, role_embedding: List[float], top_k: int = 20, use_llm_ranking: bool = True) -> List[Dict]:
    """
    Find best talent matches for a character role (LEGACY - single vector).
    
    Args:
        role: Role requirements dictionary
        role_embedding: Embedding vector for the role
        top_k: Number of candidates to retrieve from vector search
        use_llm_ranking: Whether to use LLM for detailed evaluation (slower but more accurate)
    
    Returns:
        List of matched candidates with scores and reasoning
    """
    print(f"    🔍 Searching ChromaDB for {role.get('character_name')}...")
    
    # Step 1: Vector search in ChromaDB (FAST - uses pre-computed embeddings)
    vector_results = chroma_client.search_talent(
        query_embedding=role_embedding,
        n_results=top_k
    )
    
    if not vector_results or not vector_results['ids'] or len(vector_results['ids'][0]) == 0:
        print(f"    ⚠️  No candidates found")
        return []
    
    print(f"    ✅ Found {len(vector_results['ids'][0])} candidates from vector search")
    
    # Step 2: Quick scoring based on vector similarity
    candidates = []
    
    for i, (talent_id, metadata, distance) in enumerate(zip(
        vector_results['ids'][0],
        vector_results['metadatas'][0],
        vector_results['distances'][0] if 'distances' in vector_results else [0] * len(vector_results['ids'][0])
    )):
        # Parse profile from metadata
        profile = json.loads(metadata.get('profile_json', '{}'))
        
        # Calculate similarity score (ChromaDB returns distance, convert to similarity)
        # Lower distance = higher similarity
        similarity_score = 1 / (1 + distance) if distance > 0 else 1.0
        
        # Initial score based on vector similarity
        base_score = similarity_score
        
        # Diversity boost
        if is_underrepresented(profile):
            base_score += 0.05
        
        # Experience boost
        years_exp = profile.get('experience', {}).get('years', 0)
        if years_exp > 5:
            base_score += 0.02
        
        candidates.append({
            "talent_id": talent_id,
            "talent_name": profile.get('name', 'Unknown'),
            "profile": profile,
            "match_score": round(base_score, 2),
            "similarity_score": round(similarity_score, 2),
            "llm_score": None,
            "reasoning": "Vector similarity match",
            "is_overlooked": is_overlooked_talent(profile, similarity_score)
        })
    
    # Sort by score
    candidates.sort(key=lambda x: x['match_score'], reverse=True)
    
    # Step 3: LLM-based detailed evaluation for top candidates only (OPTIMIZED - Single call)
    if use_llm_ranking:
        print(f"    🤖 Running LLM evaluation for top 10 candidates (1 batch call)...")
        llm = llm_client.get_flash_llm(temperature=0.5)
        
        # Evaluate all top 10 candidates in a SINGLE LLM call
        top_candidates = candidates[:10]
        evaluations = evaluate_candidates_batch(llm, role, top_candidates)
        
        # Update candidates with LLM results
        for candidate, evaluation in zip(top_candidates, evaluations):
            candidate['llm_score'] = evaluation['score']
            candidate['reasoning'] = evaluation['reasoning']
            
            # Recalculate final score with LLM input
            similarity_score = candidate['similarity_score']
            final_score = (similarity_score * 0.6) + (evaluation['score'] * 0.04)  # 60% similarity, 40% LLM (normalized)
            
            if is_underrepresented(candidate['profile']):
                final_score += 0.05
            
            candidate['match_score'] = round(final_score, 2)
        
        # Re-sort after LLM evaluation
        candidates.sort(key=lambda x: x['match_score'], reverse=True)
        print(f"    ✅ LLM evaluation complete")
    
    return candidates[:10]  # Return top 10


def evaluate_candidates_batch(llm, role: Dict, candidates: List[Dict]) -> List[Dict]:
    """
    Use LLM to evaluate multiple candidates in a single call (OPTIMIZED)
    
    Args:
        llm: Language model instance
        role: Role requirements dictionary
        candidates: List of candidate dictionaries (max 5)
    
    Returns:
        List of evaluations: [{"score": float, "reasoning": str}, ...]
    """
    # Build prompt with all candidates
    candidates_text = []
    for i, candidate in enumerate(candidates, 1):
        profile = candidate['profile']
        candidates_text.append(f"""
CANDIDATE {i}:
Name: {profile.get('name')}
Age: {profile.get('demographics', {}).get('age')}
Gender: {profile.get('demographics', {}).get('gender')}
Ethnicity: {profile.get('demographics', {}).get('ethnicity')}
Skills: {', '.join(profile.get('skills', [])[:5])}
Experience: {profile.get('experience', {}).get('years', 0)} years
Build: {profile.get('physical_attributes', {}).get('build')}
Height: {profile.get('physical_attributes', {}).get('height')}
Notable: {profile.get('experience', {}).get('notable_work', 'N/A')}
""")
    
    prompt = f"""
You are a casting director evaluating multiple candidates for a single role.

ROLE REQUIREMENTS:
Character: {role.get('character_name')}
Importance: {role.get('importance')}
Demographics: {json.dumps(role.get('demographics', {}))}
Skills Required: {', '.join(role.get('skills_required', [])[:5])}
Personality: {', '.join(role.get('personality_traits', [])[:3])}
Physical: {', '.join(role.get('physical_requirements', [])[:3])}

{''.join(candidates_text)}

Rate each candidate on a scale of 1-10 considering:
- Skill alignment (40%)
- Physical match (20%)  
- Experience relevance (25%)
- Unique qualities (15%)

Respond with a JSON array with exactly {len(candidates)} evaluations:
[
    {{
        "candidate_number": 1,
        "score": <number 1-10>,
        "reasoning": "Brief 1-2 sentence explanation"
    }},
    ...
]
"""
    
    try:
        response = llm.invoke(prompt)
        content = response.content
        
        # Extract JSON array
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        # Remove any text before [ or after ]
        start_idx = content.find('[')
        end_idx = content.rfind(']') + 1
        if start_idx != -1 and end_idx > start_idx:
            content = content[start_idx:end_idx]
        
        results = json.loads(content)
        
        # Validate and return evaluations in order
        evaluations = []
        for i in range(len(candidates)):
            if i < len(results):
                evaluations.append({
                    "score": float(results[i].get('score', 5.0)),
                    "reasoning": results[i].get('reasoning', 'No reasoning provided')
                })
            else:
                evaluations.append({
                    "score": 5.0,
                    "reasoning": "Unable to evaluate"
                })
        
        return evaluations
        
    except Exception as e:
        print(f"    ⚠️  Error in batch LLM evaluation: {e}")
        # Fallback to default scores
        return [{"score": 5.0, "reasoning": "Unable to evaluate"} for _ in candidates]


def evaluate_candidate_fit(llm, role: Dict, profile: Dict) -> tuple:
    """
    DEPRECATED: Use evaluate_candidates_batch instead
    Legacy single-candidate evaluation (kept for backward compatibility)
    
    Returns:
        (score: float 1-10, reasoning: str)
    """
    prompt = f"""
You are a casting director evaluating talent for a role.

ROLE REQUIREMENTS:
Character: {role.get('character_name')}
Importance: {role.get('importance')}
Demographics: {json.dumps(role.get('demographics', {}))}
Skills Required: {', '.join(role.get('skills_required', []))}
Personality: {', '.join(role.get('personality_traits', []))}
Physical: {', '.join(role.get('physical_requirements', []))}

CANDIDATE PROFILE:
Name: {profile.get('name')}
Age: {profile.get('demographics', {}).get('age')}
Gender: {profile.get('demographics', {}).get('gender')}
Ethnicity: {profile.get('demographics', {}).get('ethnicity')}
Skills: {', '.join(profile.get('skills', []))}
Experience: {profile.get('experience', {}).get('years', 0)} years
Build: {profile.get('physical_attributes', {}).get('build')}

Rate this candidate on a scale of 1-10 considering:
- Skill alignment (40%)
- Physical match (20%)
- Experience relevance (25%)
- Unique qualities (15%)

Respond in JSON:
{{
    "score": <number 1-10>,
    "reasoning": "Brief explanation of score",
    "green_flags": ["positive aspect 1", "positive aspect 2"],
    "red_flags": ["concern 1"] or []
}}
"""
    
    try:
        response = llm.invoke(prompt)
        content = response.content
        
        # Extract JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        result = json.loads(content)
        score = result.get('score', 5.0)
        reasoning = result.get('reasoning', 'No reasoning provided')
        
        return float(score), reasoning
    except Exception as e:
        print(f"Error in LLM evaluation: {e}")
        return 5.0, "Unable to evaluate"


def is_underrepresented(profile: Dict) -> bool:
    """Check if candidate is from underrepresented group"""
    underrep_ethnicities = ["Black", "Hispanic/Latino", "Native American", 
                            "Pacific Islander", "Middle Eastern"]
    ethnicity = profile.get('demographics', {}).get('ethnicity', '')
    return ethnicity in underrep_ethnicities


def is_overlooked_talent(profile: Dict, similarity_score: float) -> bool:
    """
    Identify overlooked talent: high skill match but may not be traditionally visible
    """
    skills = profile.get('skills', [])
    unique_combo = len(skills) >= 4  # Multiple skills
    experience = profile.get('experience', {}).get('years', 0)
    
    # High skills but moderate similarity suggests unique combination
    return unique_combo and similarity_score > 0.7 and experience > 5
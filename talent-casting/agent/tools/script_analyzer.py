from langchain_core.tools import tool
from typing import Dict, List
import json
import PyPDF2
from docx import Document
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_client import llm_client

@tool
def analyze_script(script_text: str) -> Dict:
    """
    Analyzes a casting script and extracts character requirements.
    
    Args:
        script_text: The full text of the casting script
    
    Returns:
        Dictionary containing project info and role requirements
    """
    llm = llm_client.get_pro_llm(temperature=0.3)  # Lower temp for structured output
    
    prompt = f"""
You are an expert casting director analyzing a script. Extract detailed character requirements.

SCRIPT:
{script_text[:4000]}  # Limit for token management

Extract the following information in JSON format:
{{
    "project_title": "Title of the project",
    "genre": "Genre (drama, action, comedy, etc.)",
    "summary": "Brief 2-sentence summary",
    "roles": [
        {{
            "character_name": "Character's name",
            "importance": "lead | supporting | minor",
            "demographics": {{
                "age_range": "e.g., 25-35",
                "gender": "male | female | non-binary | any",
                "ethnicity": "open | specific ethnicity"
            }},
            "physical_requirements": ["height", "build", "distinctive features"],
            "skills_required": ["acting", "singing", "martial arts", etc.],
            "personality_traits": ["confident", "vulnerable", "authoritative"],
            "emotional_range": ["anger", "joy", "grief"],
            "character_arc": "Brief character journey",
            "key_scenes": ["Scene 1 description", "Scene 2 description"]
        }}
    ]
}}

Return ONLY valid JSON, no additional text.
"""
    
    response = llm.invoke(prompt)
    
    # Parse JSON from response
    try:
        # Extract JSON from markdown code blocks if present
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        result = json.loads(content)
        return result
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        print(f"Response: {response.content}")
        # Return a minimal structure
        return {
            "project_title": "Unknown Project",
            "genre": "Unknown",
            "summary": script_text[:200],
            "roles": []
        }


def parse_script_file(file_path: str) -> str:
    """
    Parse script from PDF, DOCX, or TXT file
    
    Args:
        file_path: Path to the script file
    
    Returns:
        Extracted text content
    """
    _, ext = os.path.splitext(file_path.lower())
    
    if ext == '.pdf':
        return parse_pdf(file_path)
    elif ext == '.docx':
        return parse_docx(file_path)
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        raise ValueError(f"Unsupported file format: {ext}")


def parse_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    text = ""
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
    return text


def parse_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    doc = Document(file_path)
    text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    return text


def generate_role_embeddings_multivector(role: Dict) -> Dict[str, List[float]]:
    """
    Generate multi-vector embeddings for a role (separate embeddings per feature category)
    Uses OpenAI embedding model configured in .env (default: text-embedding-3-small).

    Args:
        role: Role dictionary with character requirements

    Returns:
        Dictionary with keys: 'skills', 'demographics', 'physical', 'experience'
        Each value is an embedding vector (dimensions based on EMBEDDING_DIMENSIONS in .env)
    """
    embeddings = llm_client.get_embeddings()
    
    # Skills embedding (40% weight in matching)
    skills_text = f"Skills: {', '.join(role.get('skills_required', []))}"
    if role.get('personality_traits'):
        skills_text += f" | Personality: {', '.join(role.get('personality_traits', []))}"
    
    # Demographics embedding (20% weight)
    demographics = role.get('demographics', {})
    demo_text = f"Age {demographics.get('age_range', 'any')} | {demographics.get('gender', 'any')} | {demographics.get('ethnicity', 'open')}"
    
    # Physical attributes embedding (20% weight)
    physical_text = f"Physical: {', '.join(role.get('physical_requirements', []))}"
    
    # Experience embedding (20% weight)
    experience_text = f"Importance: {role.get('importance', 'unknown')} | Character: {role.get('character_name', 'Unknown')}"
    if role.get('emotional_range'):
        experience_text += f" | Emotional range: {', '.join(role.get('emotional_range', []))}"
    
    # Generate embeddings
    return {
        'skills': embeddings.embed_query(skills_text),
        'demographics': embeddings.embed_query(demo_text),
        'physical': embeddings.embed_query(physical_text),
        'experience': embeddings.embed_query(experience_text)
    }


def generate_role_embedding(role: Dict) -> List[float]:
    """
    Generate embedding for a role description (LEGACY - single vector)
    Uses OpenAI embedding model configured in .env (default: text-embedding-3-small).

    Args:
        role: Role dictionary with character requirements

    Returns:
        Embedding vector (dimensions based on EMBEDDING_DIMENSIONS in .env)
    """
    embeddings = llm_client.get_embeddings()
    
    # Create searchable text from role - MATCH TALENT PROFILE FORMAT
    # This ensures semantic similarity works correctly
    text_parts = [
        role.get('character_name', 'Unknown'),
        f"Age {role.get('demographics', {}).get('age_range', 'any')}",
        role.get('demographics', {}).get('gender', 'any'),
        role.get('demographics', {}).get('ethnicity', 'open'),
        f"Importance: {role.get('importance', 'unknown')}",
        f"Skills: {', '.join(role.get('skills_required', []))}",
        f"Personality: {', '.join(role.get('personality_traits', []))}",
        f"Physical: {', '.join(role.get('physical_requirements', []))}"
    ]
    role_text = " | ".join(text_parts)
    
    embedding_vector = embeddings.embed_query(role_text)
    return embedding_vector
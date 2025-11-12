from langchain_core.tools import tool
from typing import Dict, List
import json
from datetime import datetime

@tool
def generate_casting_report(
    project_info: Dict,
    roles_with_matches: List[Dict],
    video_analyses: List[Dict] = None
) -> Dict:
    """
    Generate comprehensive casting report with all recommendations.
    
    Args:
        project_info: Project title, genre, summary
        roles_with_matches: List of roles with matched candidates
        video_analyses: Optional video analysis results
    
    Returns:
        Complete casting report with diversity metrics
    """
    report = {
        "report_id": f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "generated_at": datetime.now().isoformat(),
        "project": project_info,
        "summary": {
            "total_roles": len(roles_with_matches),
            "total_candidates_reviewed": sum(len(r.get('candidates', [])) for r in roles_with_matches),
            "recommendations_made": sum(1 for r in roles_with_matches if r.get('candidates'))
        },
        "roles": []
    }
    
    # Process each role
    all_ethnicities = []
    all_genders = []
    all_ages = []
    overlooked_count = 0
    
    for role_data in roles_with_matches:
        role = role_data.get('role', {})
        candidates = role_data.get('candidates', [])
        
        # Get top candidate
        top_candidate = candidates[0] if candidates else None
        
        role_report = {
            "character_name": role.get('character_name', 'Unknown'),
            "importance": role.get('importance', 'unknown'),
            "requirements": {
                "age_range": role.get('demographics', {}).get('age_range'),
                "gender": role.get('demographics', {}).get('gender'),
                "skills": role.get('skills_required', [])
            },
            "top_recommendation": None,
            "alternative_candidates": [],
            "overlooked_talent_highlighted": []
        }
        
        if top_candidate:
            profile = top_candidate.get('profile', {})
            
            role_report["top_recommendation"] = {
                "name": top_candidate.get('talent_name'),
                "match_score": top_candidate.get('match_score'),
                "reasoning": top_candidate.get('reasoning'),
                "demographics": profile.get('demographics', {}),
                "experience": profile.get('experience', {})
            }
            
            # Collect diversity data
            all_ethnicities.append(profile.get('demographics', {}).get('ethnicity', 'Unknown'))
            all_genders.append(profile.get('demographics', {}).get('gender', 'Unknown'))
            all_ages.append(profile.get('demographics', {}).get('age', 0))
        
        # Alternative candidates (2-4)
        for candidate in candidates[1:4]:
            profile = candidate.get('profile', {})
            role_report["alternative_candidates"].append({
                "name": candidate.get('talent_name'),
                "match_score": candidate.get('match_score'),
                "reasoning": candidate.get('reasoning')[:100] + "..."
            })
        
        # Overlooked talent
        for candidate in candidates:
            if candidate.get('is_overlooked'):
                overlooked_count += 1
                profile = candidate.get('profile', {})
                role_report["overlooked_talent_highlighted"].append({
                    "name": candidate.get('talent_name'),
                    "why_overlooked": "Unique skill combination and strong experience",
                    "skills": profile.get('skills', [])
                })
        
        report["roles"].append(role_report)
    
    # Calculate diversity metrics
    report["diversity_metrics"] = calculate_diversity_metrics(
        all_ethnicities, all_genders, all_ages
    )
    
    report["insights"] = {
        "overlooked_talent_discovered": overlooked_count,
        "diversity_score": calculate_diversity_score(report["diversity_metrics"]),
        "recommendations": generate_insights(report)
    }
    
    return report


def calculate_diversity_metrics(ethnicities: List[str], genders: List[str], ages: List[int]) -> Dict:
    """Calculate diversity distribution"""
    from collections import Counter
    
    ethnicity_dist = Counter(ethnicities)
    gender_dist = Counter(genders)
    
    age_ranges = {
        "18-25": 0,
        "26-35": 0,
        "36-45": 0,
        "46-55": 0,
        "56+": 0
    }
    
    for age in ages:
        if 18 <= age <= 25:
            age_ranges["18-25"] += 1
        elif 26 <= age <= 35:
            age_ranges["26-35"] += 1
        elif 36 <= age <= 45:
            age_ranges["36-45"] += 1
        elif 46 <= age <= 55:
            age_ranges["46-55"] += 1
        else:
            age_ranges["56+"] += 1
    
    return {
        "ethnicity_distribution": dict(ethnicity_dist),
        "gender_distribution": dict(gender_dist),
        "age_distribution": age_ranges
    }


def calculate_diversity_score(metrics: Dict) -> float:
    """Calculate overall diversity score (0-100)"""
    # Simple diversity score based on distribution evenness
    ethnicity_count = len(metrics.get("ethnicity_distribution", {}))
    gender_count = len(metrics.get("gender_distribution", {}))
    
    # More diverse = higher score
    score = min(100, (ethnicity_count * 15) + (gender_count * 20) + 30)
    return round(score, 1)


def generate_insights(report: Dict) -> List[str]:
    """Generate actionable insights from the report"""
    insights = []
    
    diversity_score = report.get("insights", {}).get("diversity_score", 0)
    if diversity_score < 50:
        insights.append("Consider expanding search to include more diverse talent pools")
    
    overlooked = report.get("insights", {}).get("overlooked_talent_discovered", 0)
    if overlooked > 0:
        insights.append(f"Discovered {overlooked} overlooked talent candidates with unique skill combinations")
    
    insights.append("All recommendations based on skill match, experience, and character fit")
    
    return insights
import logging
from config import Config
from app.services.extractor import extract_skills, parse_full_candidate
from app.services.matcher import (
    compute_semantic_similarity,
    compute_skill_match,
    compute_experience_score
)

logger = logging.getLogger(__name__)

def evaluate_candidate_against_job(raw_resume_text: str, filename: str, job_posting) -> dict:
    """
    Evaluates a candidate's resume against a JobPosting model object.
    Returns complete evaluation data dict ready for database saving or response.
    """
    # 1. Parse candidate profile
    candidate_profile = parse_full_candidate(raw_resume_text, filename)
    
    # 2. Extract or use JD required skills
    jd_skills = job_posting.required_skills
    if not jd_skills:
        jd_skills = extract_skills(job_posting.description)
        
    # 3. Compute component scores
    semantic_score = compute_semantic_similarity(job_posting.description, raw_resume_text)
    skill_analysis = compute_skill_match(jd_skills, candidate_profile['parsed_skills'])
    skill_score = skill_analysis['skill_score']
    
    exp_score = compute_experience_score(job_posting.min_experience, candidate_profile['experience_years'])
    
    # 4. Compute Weighted Overall Match Score
    w_sem = getattr(Config, 'WEIGHT_SEMANTIC', 0.40)
    w_skill = getattr(Config, 'WEIGHT_SKILL', 0.40)
    w_exp = getattr(Config, 'WEIGHT_EXPERIENCE', 0.20)
    
    overall_score = (w_sem * semantic_score) + (w_skill * skill_score) + (w_exp * exp_score)
    overall_score = round(max(0.0, min(100.0, overall_score)), 1)
    
    # 5. Generate Strengths & Weaknesses
    strengths = []
    weaknesses = []
    
    # Skill feedback
    matched_count = len(skill_analysis['matched_skills'])
    missing_count = len(skill_analysis['missing_skills'])
    
    if matched_count > 0:
        top_matched = ", ".join(skill_analysis['matched_skills'][:4])
        strengths.append(f"Matches {matched_count} core skills: {top_matched}")
    if missing_count > 0:
        top_missing = ", ".join(skill_analysis['missing_skills'][:4])
        weaknesses.append(f"Lacks {missing_count} required skills: {top_missing}")
    else:
        strengths.append("Possesses 100% of required technical skills.")
        
    # Semantic similarity feedback
    if semantic_score >= 75.0:
        strengths.append(f"High semantic alignment with job description ({semantic_score}% match).")
    elif semantic_score < 45.0:
        weaknesses.append(f"Low domain semantic similarity ({semantic_score}% match).")
        
    # Experience feedback
    cand_exp = candidate_profile['experience_years']
    min_exp = job_posting.min_experience
    if min_exp > 0:
        if cand_exp >= min_exp:
            strengths.append(f"Meets/exceeds experience requirement ({cand_exp} yrs vs {min_exp} yrs required).")
        else:
            weaknesses.append(f"Below target experience level ({cand_exp} yrs vs {min_exp} yrs required).")
            
    # Certification bonus feedback
    if candidate_profile['certifications']:
        strengths.append(f"Holds industry certifications: {', '.join(candidate_profile['certifications'])}")
        
    # Default fallbacks if empty
    if not strengths:
        strengths.append("Displays baseline technical background.")
    if not weaknesses:
        weaknesses.append("No critical skill or experience deficiencies identified.")

    # 6. Determine Hiring Recommendation
    thresholds = getattr(Config, 'HIRING_THRESHOLDS', {
        'STRONG_HIRE': 80.0,
        'HIRE': 65.0,
        'CONSIDER': 50.0,
        'REJECT': 0.0
    })
    
    if overall_score >= thresholds['STRONG_HIRE']:
        hiring_recommendation = "Strong Hire"
    elif overall_score >= thresholds['HIRE']:
        hiring_recommendation = "Hire"
    elif overall_score >= thresholds['CONSIDER']:
        hiring_recommendation = "Consider"
    else:
        hiring_recommendation = "Reject"
        
    # 7. Generate Natural Language Explanation
    explanation_summary = (
        f"Candidate {candidate_profile['candidate_name']} scored {overall_score}% overall. "
        f"They demonstrate a {skill_score}% skill alignment, matching {matched_count} key skills. "
        f"Semantic contextual similarity is {semantic_score}%. "
        f"Recommendation: {hiring_recommendation} based on role requirements."
    )
    
    return {
        'job_id': job_posting.id,
        'candidate_name': candidate_profile['candidate_name'],
        'email': candidate_profile['email'],
        'phone': candidate_profile['phone'],
        'linkedin': candidate_profile['linkedin'],
        'github': candidate_profile['github'],
        'filename': filename,
        'raw_text': raw_resume_text,
        'parsed_skills': candidate_profile['parsed_skills'],
        'matched_skills': skill_analysis['matched_skills'],
        'missing_skills': skill_analysis['missing_skills'],
        'extra_skills': skill_analysis['extra_skills'],
        'experience_years': candidate_profile['experience_years'],
        'education_info': candidate_profile['education_info'],
        'certifications': candidate_profile['certifications'],
        'projects': candidate_profile.get('projects', []),
        'overall_score': overall_score,
        'semantic_score': semantic_score,
        'skill_score': skill_score,
        'experience_score': exp_score,
        'strengths': strengths,
        'weaknesses': weaknesses,
        'hiring_recommendation': hiring_recommendation,
        'explanation_summary': explanation_summary
    }

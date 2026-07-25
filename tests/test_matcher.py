import pytest
from app.services.extractor import extract_skills, extract_email, extract_experience_years
from app.services.matcher import compute_semantic_similarity, compute_skill_match, compute_experience_score

def test_extract_skills():
    text = "Experienced in Python, Flask, Docker, and PostgreSQL. Familiar with React."
    skills = extract_skills(text)
    assert "python" in skills
    assert "flask" in skills
    assert "docker" in skills
    assert "postgresql" in skills
    assert "react" in skills

def test_extract_email():
    text = "Contact me at john.doe@techcorp.io or call (555) 123-4567"
    email = extract_email(text)
    assert email == "john.doe@techcorp.io"

def test_extract_experience_years():
    text = "Over 5+ years of experience building Python backend systems."
    exp = extract_experience_years(text)
    assert exp == 5.0

def test_compute_skill_match():
    jd_skills = ["Python", "Flask", "React", "Docker", "AWS"]
    cand_skills = ["Python", "Flask", "Docker", "Git"]
    
    result = compute_skill_match(jd_skills, cand_skills)
    assert "Python" in result['matched_skills']
    assert "React" in result['missing_skills']
    assert "Git" in result['extra_skills']
    assert result['skill_score'] == 60.0

def test_semantic_similarity():
    jd = "Senior Python engineer with Flask and Docker experience."
    resume_good = "Python developer skilled in Flask, FastAPI, Docker, and AWS."
    resume_bad = "Chef with 10 years experience cooking Italian food."
    
    score_good = compute_semantic_similarity(jd, resume_good)
    score_bad = compute_semantic_similarity(jd, resume_bad)
    
    assert score_good > score_bad
    assert score_good >= 50.0

from datetime import datetime, timezone
from app.models import db

class CandidateEvaluation(db.Model):
    __tablename__ = 'candidate_evaluations'
    
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_postings.id'), nullable=False)
    
    candidate_name = db.Column(db.String(150), default='Unknown Candidate')
    email = db.Column(db.String(120), default='')
    phone = db.Column(db.String(50), default='')
    linkedin = db.Column(db.String(255), default='')
    github = db.Column(db.String(255), default='')
    filename = db.Column(db.String(255), nullable=False)
    raw_text = db.Column(db.Text, default='')
    
    parsed_skills = db.Column(db.JSON, default=list)
    matched_skills = db.Column(db.JSON, default=list)
    missing_skills = db.Column(db.JSON, default=list)
    extra_skills = db.Column(db.JSON, default=list)
    
    experience_years = db.Column(db.Float, default=0.0)
    education_info = db.Column(db.JSON, default=list)
    certifications = db.Column(db.JSON, default=list)
    projects = db.Column(db.JSON, default=list)
    
    overall_score = db.Column(db.Float, default=0.0)
    semantic_score = db.Column(db.Float, default=0.0)
    skill_score = db.Column(db.Float, default=0.0)
    experience_score = db.Column(db.Float, default=0.0)
    
    strengths = db.Column(db.JSON, default=list)
    weaknesses = db.Column(db.JSON, default=list)
    hiring_recommendation = db.Column(db.String(50), default='Consider')
    explanation_summary = db.Column(db.Text, default='')
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'job_id': self.job_id,
            'candidate_name': self.candidate_name,
            'email': self.email,
            'phone': self.phone,
            'linkedin': self.linkedin,
            'github': self.github,
            'filename': self.filename,
            'parsed_skills': self.parsed_skills or [],
            'matched_skills': self.matched_skills or [],
            'missing_skills': self.missing_skills or [],
            'extra_skills': self.extra_skills or [],
            'experience_years': self.experience_years,
            'education_info': self.education_info or [],
            'certifications': self.certifications or [],
            'projects': self.projects or [],
            'overall_score': round(self.overall_score, 1),
            'semantic_score': round(self.semantic_score, 1),
            'skill_score': round(self.skill_score, 1),
            'experience_score': round(self.experience_score, 1),
            'strengths': self.strengths or [],
            'weaknesses': self.weaknesses or [],
            'hiring_recommendation': self.hiring_recommendation,
            'explanation_summary': self.explanation_summary,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

from datetime import datetime, timezone
from app.models import db

class JobPosting(db.Model):
    __tablename__ = 'job_postings'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), default='Engineering')
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.JSON, default=list)
    min_experience = db.Column(db.Float, default=0.0)
    education_level = db.Column(db.String(100), default='Bachelor')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    evaluations = db.relationship('CandidateEvaluation', backref='job_posting', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'department': self.department,
            'description': self.description,
            'required_skills': self.required_skills or [],
            'min_experience': self.min_experience,
            'education_level': self.education_level,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'candidate_count': len(self.evaluations)
        }

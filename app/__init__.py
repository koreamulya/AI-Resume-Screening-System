import os
import logging
from flask import Flask
from config import Config
from app.models import db

def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    
    # Configure Logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )
    
    # Ensure Upload Folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize Database Extensions
    db.init_app(app)
    
    # Import Models to register with SQLAlchemy
    from app.models.job import JobPosting
    from app.models.candidate import CandidateEvaluation
    
    with app.app_context():
        db.create_all()
        seed_initial_data(db, JobPosting)
        
    # Register Blueprints
    from app.routes.main import main_bp
    from app.routes.api import api_bp
    from app.routes.jobs import jobs_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(jobs_bp, url_prefix='/jobs')
    
    return app

def seed_initial_data(db_instance, JobPostingClass):
    """Seed initial sample job posting if database is empty."""
    if JobPostingClass.query.count() == 0:
        sample_jd = JobPostingClass(
            title="Senior Full-Stack Python Engineer",
            department="Engineering",
            description=(
                "We are seeking an experienced Senior Full-Stack Python Engineer to design, build, and maintain "
                "scalable web applications and AI services. Requirements: 5+ years of experience with Python, "
                "Flask/Django, React or Vue.js, PostgreSQL, Docker, and AWS. Strong understanding of REST APIs, "
                "CI/CD pipelines, Git, Unit Testing, and Microservices architecture. Knowledge of NLP or Machine Learning is a huge plus."
            ),
            required_skills=["python", "flask", "react", "postgresql", "docker", "aws", "git", "rest api", "unit testing", "nlp"],
            min_experience=5.0,
            education_level="Bachelor's"
        )
        db_instance.session.add(sample_jd)
        db_instance.session.commit()

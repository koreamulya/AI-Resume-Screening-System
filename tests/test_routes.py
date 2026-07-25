import io
import pytest
from app import create_app
from app.models import db
from app.models.job import JobPosting

class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test-key'
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
    WEIGHT_SEMANTIC = 0.40
    WEIGHT_SKILL = 0.40
    WEIGHT_EXPERIENCE = 0.20

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_dashboard_route(client):
    res = client.get('/')
    assert res.status_code == 200
    assert b"Candidate Leaderboard" in res.data or b"ResuMatch" in res.data

def test_manage_jobs_route(client):
    res = client.get('/jobs/manage')
    assert res.status_code == 200
    assert b"Create New Job Posting" in res.data

def test_api_upload_resumes(client):
    # Get seeded job
    with client.application.app_context():
        job = JobPosting.query.first()
        job_id = job.id
        
    resume_content = b"Alex Morgan\nEmail: alex@dev.com\n5 years experience in Python, Flask, React, Docker, AWS."
    data = {
        'job_id': job_id,
        'resumes': (io.BytesIO(resume_content), 'alex_resume.txt')
    }
    
    response = client.post('/api/upload_resumes', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['processed_count'] == 1
    assert json_data['results'][0]['candidate_name'] == "Alex Morgan"
    assert json_data['results'][0]['overall_score'] > 50.0

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'anti-gravity-super-secret-key-2026'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'ai_resume_screener.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
    
    # Evaluation Weights for Match Score (Total = 1.0)
    WEIGHT_SEMANTIC = 0.40
    WEIGHT_SKILL = 0.40
    WEIGHT_EXPERIENCE = 0.20
    
    # Matching Thresholds
    HIRING_THRESHOLDS = {
        'STRONG_HIRE': 80.0,
        'HIRE': 65.0,
        'CONSIDER': 50.0,
        'REJECT': 0.0
    }

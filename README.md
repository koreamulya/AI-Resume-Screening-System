# ResuMatch AI - Intelligent AI Resume Screening & Candidate Ranking System

ResuMatch AI is a production-ready, full-stack AI Resume Screening Web Application built with Python, Flask, SQLAlchemy, modern NLP techniques (SentenceTransformers & TF-IDF), and a modern dark glassmorphism dashboard UI.

---

## 🌟 Key Features

1. **Multi-Format Resume Parsing**: Supports PDF, DOCX, and TXT resumes with automatic text extraction, unicode cleaning, and layout normalization.
2. **Flexible Job Description Input**: Paste job description text or upload JD files (.pdf, .docx, .txt).
3. **Automated Information & Skill Extractor**: Extracts Candidate Name, Email, Phone Number, LinkedIn, GitHub, Years of Experience, Education Degrees, Certifications, and Technical Skills using custom taxonomy matching.
4. **Hybrid NLP Semantic Matching Engine**:
   - **Semantic Score (40% Weight)**: SentenceTransformer (`all-MiniLM-L6-v2`) or TF-IDF Cosine Similarity.
   - **Skill Match Score (40% Weight)**: Skill intersection, Jaccard similarity, matched skills, missing skills, and extra skills breakdown.
   - **Experience Score (20% Weight)**: Evaluates total years of experience against job requirements.
5. **Explainable AI Candidate Rankings**: Automatically computes Overall Match Score (0–100%) and generates natural language explanations, key candidate strengths, skill gaps/weaknesses, and hiring recommendations (`Strong Hire`, `Hire`, `Consider`, `Reject`).
6. **Batch Resume Processing**: Drag & drop multi-file upload with async REST API processing and real-time upload progress.
7. **Interactive HR Dashboard**:
   - Ranked Leaderboard with search, filter, and sorting.
   - Analytics charts (Hiring Recommendation Doughnut & Candidate Comparison Bar Chart via Chart.js).
   - Candidate Deep-Dive Scorecards with color-coded skill badges.

---

## 🏗️ Architecture & Technology Choices

```
                               ┌────────────────────────────────┐
                               │   Browser Dashboard (HTML5)    │
                               │  Vanilla CSS / JS / Chart.js   │
                               └───────────────┬────────────────┘
                                               │
                                       REST APIs / HTML
                                               │
                               ┌───────────────▼────────────────┐
                               │     Flask Application Server   │
                               │   (Blueprints, REST API Layer) │
                               └───────────────┬────────────────┘
                                               │
               ┌───────────────────────────────┼───────────────────────────────┐
               │                               │                               │
┌──────────────▼──────────────┐ ┌──────────────▼──────────────┐ ┌──────────────▼──────────────┐
│   Document Parser Service   │ │    NLP Matching Engine      │ │   Database Layer (SQLite)   │
│   - pypdf / pdfplumber      │ │   - SentenceTransformers    │ │   - SQLAlchemy ORM          │
│   - python-docx             │ │   - Scikit-learn TF-IDF     │ │   - JobPosting Model        │
│   - Text Normalization      │ │   - Skill & Entity Extractor│ │   - CandidateEvaluation     │
└─────────────────────────────┘ └─────────────────────────────┘ └─────────────────────────────┘
```

### Technology Stack:
- **Backend Framework**: Flask 3.0+
- **Database**: SQLite (SQLAlchemy ORM) - easily migratable to PostgreSQL via `DATABASE_URL`.
- **NLP & Embedding Models**:
  - `sentence-transformers` (`all-MiniLM-L6-v2`) for dense semantic vector embeddings.
  - `scikit-learn` (TF-IDF Vectorizer + Cosine Similarity) as lightweight fallback.
- **Document Parsers**: `pypdf` & `python-docx`.
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism Design System, Custom Tokens, Google Fonts Inter & Outfit), Vanilla JavaScript ES6+, FontAwesome 6, Chart.js.
- **Testing**: `pytest`.

---

## 📁 Project Directory Structure

```
Anti_proj/
├── app/
│   ├── __init__.py              # Flask app factory & initial database seeder
│   ├── models/
│   │   ├── __init__.py          # SQLAlchemy instance
│   │   ├── job.py               # JobPosting database model
│   │   └── candidate.py         # CandidateEvaluation database model
│   ├── services/
│   │   ├── __init__.py
│   │   ├── parser.py            # PDF, DOCX, TXT document parser & text cleaner
│   │   ├── extractor.py         # Entity, skill taxonomy, and contact info extractor
│   │   ├── matcher.py           # NLP SentenceTransformer & TF-IDF similarity matcher
│   │   └── evaluator.py         # Score aggregator & AI explanation generator
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main.py              # Web Dashboard & Candidate Detail UI routes
│   │   ├── api.py               # REST API endpoints (Batch Upload, Search, Filter)
│   │   └── jobs.py              # Job Posting management routes
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css        # Dark Glassmorphism CSS Design System
│   │   └── js/
│   │       ├── main.js          # Drag & drop upload & AJAX handlers
│   │       └── dashboard.js     # Chart.js visualization & table filters
│   └── templates/
│       ├── base.html            # Base Jinja layout
│       ├── dashboard.html       # Candidate Leaderboard & Analytics overview
│       ├── candidate_detail.html# Deep-dive candidate scorecard & AI analysis
│       └── job_manage.html      # Job Posting editor & list view
├── sample_data/                 # Pre-configured Sample Resumes & Job Descriptions
│   ├── sample_jd_senior_python_dev.txt
│   ├── sample_resume_alex_dev.txt
│   ├── sample_resume_sarah_ds.txt
│   └── sample_resume_john_junior.txt
├── tests/                       # Automated Pytest Suite
│   ├── __init__.py
│   ├── test_parser.py           # Unit tests for resume parsing
│   ├── test_matcher.py          # Unit tests for NLP matching & skill extraction
│   └── test_routes.py           # Flask integration tests
├── uploads/                     # File upload storage directory
├── config.py                    # App configuration (paths, DB URI, score weights)
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
└── run.py                       # Application entry point script
```

---

## ⚡ Installation & Setup Instructions

### Prerequisites
- Python 3.10 or higher
- `pip` package manager

### Step 1: Clone / Navigate to Project Directory
```bash
cd Anti_proj
```

### Step 2: Create & Activate Virtual Environment
On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 Running the Application

Start the Flask development server:
```bash
python run.py
```
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧪 Running Automated Tests

Run the complete test suite using `pytest`:
```bash
pytest tests/ -v
```

All unit and integration tests will verify document parsing, skill extraction, similarity score calculations, and Flask HTTP API routes.

---

## 📊 Using Sample Data

The project includes pre-built sample Job Descriptions and Resumes under `sample_data/`:
1. Navigate to **Job Postings** (`http://127.0.0.1:5000/jobs/manage`).
2. Create a new job or use the pre-seeded **Senior Full-Stack Python Engineer** position.
3. Click **Upload Resumes for this Job** on the dashboard.
4. Drag and drop the sample resume files from `sample_data/` (`sample_resume_alex_dev.txt`, `sample_resume_sarah_ds.txt`, `sample_resume_john_junior.txt`).
5. Click **Start AI Evaluation**.
6. View candidate rank ordering on the interactive leaderboard and click **View** to inspect individual AI scorecards.

---

## 🌐 Production Deployment Guide

To deploy this application to a cloud environment (e.g. AWS, Render, DigitalOcean, Heroku):

1. **Database Migration**: Set the `DATABASE_URL` environment variable to a managed PostgreSQL instance:
   ```bash
   export DATABASE_URL="postgresql://user:password@localhost:5432/resumatch"
   ```
2. **WSGI Production Server**: Install and run with `gunicorn`:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 run:app
   ```
3. **Reverse Proxy (Nginx)**: Configure Nginx as a reverse proxy for SSL/TLS termination and static asset caching.
4. **Environment Variables**:
   - `SECRET_KEY`: Set a secure random key.
   - `FLASK_ENV`: Set to `production`.

---

## 📋 List of Assumptions Made

1. **Offline & Zero-Cost NLP**: Designed to operate entirely locally without requiring paid third-party API keys (e.g., OpenAI/Claude). Uses HuggingFace `sentence-transformers` with fallback to Scikit-learn TF-IDF.
2. **File Size Limit**: Upload file size is capped at 16MB per file, suitable for standard resume documents.
3. **Database**: SQLite is selected for local zero-config database storage, with full compatibility for PostgreSQL in production.

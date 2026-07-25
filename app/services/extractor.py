import os
import re

# Comprehensive Skills Database categorized by domain
SKILLS_TAXONOMY = {
    # Programming Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "golang", "go", "ruby", "php",
    "rust", "swift", "kotlin", "scala", "r", "matlab", "bash", "shell", "powershell", "html", "css", "sql",
    
    # Frameworks & Libraries
    "flask", "django", "fastapi", "react", "react.js", "vue", "vue.js", "angular", "next.js", "node.js",
    "express", "spring boot", "dot net", ".net", "laravel", "rails", "jquery", "bootstrap", "tailwind",
    
    # Machine Learning, AI & Data Science
    "machine learning", "deep learning", "nlp", "natural language processing", "computer vision",
    "scikit-learn", "tensorflow", "pytorch", "keras", "pandas", "numpy", "scipy", "opencv",
    "transformers", "huggingface", "bert", "gpt", "llm", "spacy", "nltk", "langchain", "llama",
    "data analysis", "data visualization", "matplotlib", "seaborn", "tableau", "power bi", "spark",
    
    # Cloud & DevOps
    "aws", "amazon web services", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "terraform", "ansible", "jenkins", "gitlab ci", "github actions", "ci/cd", "linux", "nginx", "apache",
    "microservices", "serverless", "cloud computing",
    
    # Databases & Caching
    "postgresql", "postgres", "mysql", "sqlite", "mongodb", "redis", "elasticsearch", "cassandra",
    "dynamodb", "oracle", "sql server", "neo4j", "database design", "orm", "sqlalchemy",
    
    # Software Engineering & Concepts
    "git", "github", "gitlab", "bitbucket", "rest api", "graphql", "grpc", "system design",
    "object oriented programming", "oop", "agile", "scrum", "kanban", "unit testing", "pytest",
    "data structures", "algorithms", "design patterns", "ci/cd pipelines",
    
    # Management & Soft Skills
    "leadership", "project management", "communication", "problem solving", "teamwork",
    "time management", "critical thinking", "mentorship", "collaboration", "agile methodology"
}

# Skill synonyms for normalization
SKILL_ALIASES = {
    "reactjs": "react",
    "react.js": "react",
    "vuejs": "vue",
    "vue.js": "vue",
    "nodejs": "node.js",
    "node": "node.js",
    "py": "python",
    "js": "javascript",
    "ts": "typescript",
    "postgres": "postgresql",
    "amazon web services": "aws",
    "google cloud platform": "gcp",
    "k8s": "kubernetes",
    "natural language processing": "nlp",
    "ml": "machine learning",
    "dl": "deep learning"
}

def extract_email(text: str) -> str:
    """Extract email address using regex."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, text)
    return match.group(0) if match else ""

def extract_phone(text: str) -> str:
    """Extract phone number using regex."""
    phone_pattern = r'(\+?\d{1,3}[\s\-]?)?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{4}'
    match = re.search(phone_pattern, text)
    return match.group(0) if match else ""

def extract_linkedin(text: str) -> str:
    """Extract LinkedIn profile URL."""
    pattern = r'(https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?|linkedin\.com/in/[a-zA-Z0-9_-]+)'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else ""

def extract_github(text: str) -> str:
    """Extract GitHub profile URL."""
    pattern = r'(https?://(?:www\.)?github\.com/[a-zA-Z0-9_-]+/?|github\.com/[a-zA-Z0-9_-]+)'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else ""

def extract_candidate_name(text: str, filename: str = "") -> str:
    """
    Extract candidate name from header lines or filename.
    """
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        for first_line in lines[:5]:
            # Skip if line looks like contact info or header label
            if re.search(r'resume|curriculum|cv|email|phone|contact|page', first_line, re.IGNORECASE):
                continue
            if '@' in first_line or re.search(r'\d{5,}', first_line):
                continue
            words = first_line.split()
            if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w.isalpha()):
                return first_line.title()
                
    # Fallback to filename
    if filename:
        clean_name = os.path.splitext(filename)[0]
        clean_name = re.sub(r'[_ -]*(resume|cv|parsed)[_ -]*', '', clean_name, flags=re.IGNORECASE)
        clean_name = re.sub(r'[^a-zA-Z\s]', ' ', clean_name).strip().title()
        if clean_name:
            return clean_name
            
    return "Candidate"

def extract_skills(text: str) -> list:
    """
    Extract matched skills from text using the taxonomy and regex token boundaries.
    Returns a deduplicated list of standardized skill strings.
    """
    text_lower = text.lower()
    extracted = set()
    
    for skill in SKILLS_TAXONOMY:
        # Regex boundary check for exact word matching
        escaped_skill = re.escape(skill)
        pattern = r'(?<![a-zA-Z0-9#+])' + escaped_skill + r'(?![a-zA-Z0-9#+])'
        if re.search(pattern, text_lower):
            normalized = SKILL_ALIASES.get(skill, skill)
            extracted.add(normalized)
            
    return sorted(list(extracted))

def extract_experience_years(text: str) -> float:
    """
    Extract total years of professional experience using numeric patterns and date range math.
    """
    text_lower = text.lower()
    
    # 1. Look for explicit mentions like "5+ years of experience", "3.5 years experience"
    exp_patterns = [
        r'(\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?\s+experience',
        r'experience(?:\s+of)?\s*(\d+(?:\.\d+)?)\s*\+?\s*years',
        r'(\d+(?:\.\d+)?)\s*\+?\s*yrs?(?:\s+of)?\s+exp'
    ]
    
    explicit_years = []
    for pattern in exp_patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            try:
                explicit_years.append(float(m))
            except ValueError:
                pass
                
    if explicit_years:
        return max(explicit_years)
        
    # 2. Date range calculation fallback (e.g. 2018 - 2023 or 2020 - Present)
    year_ranges = re.findall(r'(20\d{2}|19\d{2})\s*(?:-|–|to)\s*(20\d{2}|19\d{2}|present|current|now)', text_lower)
    total_years = 0.0
    current_year = 2026
    
    for start, end in year_ranges:
        try:
            start_yr = int(start)
            end_yr = current_year if end in ['present', 'current', 'now'] else int(end)
            diff = max(0, end_yr - start_yr)
            if 0 < diff <= 40:
                total_years += diff
        except ValueError:
            continue
            
    return round(total_years, 1)

def extract_education(text: str) -> list:
    """
    Extract education degrees and background.
    """
    degrees = []
    degree_patterns = [
        (r'\b(ph\.?d|doctor of philosophy|doctorate)\b', 'PhD'),
        (r'\b(m\.?s\.?|master of science|master\'s|masters|m\.?tech|mba)\b', 'Master\'s'),
        (r'\b(b\.?s\.?|bachelor of science|bachelor\'s|bachelors|b\.?tech|b\.?e\.?|b\.?a\.?)\b', 'Bachelor\'s'),
        (r'\b(associate degree|diploma)\b', 'Associate/Diploma')
    ]
    
    for pattern, label in degree_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            if label not in degrees:
                degrees.append(label)
                
    return degrees if degrees else ["Bachelor's (Inferred)"]

def extract_certifications(text: str) -> list:
    """
    Extract certifications from text.
    """
    certs = []
    cert_keywords = [
        "aws certified", "azure certified", "gcp certified", "pmp", "scrum master",
        "cissp", "certified kubernetes administrator", "cka", "tf certified",
        "oracle certified", "comptia"
    ]
    text_lower = text.lower()
    for cert in cert_keywords:
        if cert in text_lower:
            certs.append(cert.title())
    return certs

def parse_full_candidate(raw_text: str, filename: str = "") -> dict:
    """
    Master extractor method returning structured candidate profile dictionary.
    """
    return {
        'candidate_name': extract_candidate_name(raw_text, filename),
        'email': extract_email(raw_text),
        'phone': extract_phone(raw_text),
        'linkedin': extract_linkedin(raw_text),
        'github': extract_github(raw_text),
        'parsed_skills': extract_skills(raw_text),
        'experience_years': extract_experience_years(raw_text),
        'education_info': extract_education(raw_text),
        'certifications': extract_certifications(raw_text),
        'raw_text': raw_text
    }

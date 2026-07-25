import numpy as np
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

# Cache SentenceTransformer model to prevent reloading on every request
_ST_MODEL = None

def get_sentence_transformer():
    """Lazily load SentenceTransformer model with graceful fallback."""
    global _ST_MODEL
    if _ST_MODEL is None:
        try:
            from sentence_transformers import SentenceTransformer
            # Load compact fast model all-MiniLM-L6-v2
            _ST_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("SentenceTransformer model loaded successfully.")
        except Exception as e:
            logger.warning(f"Could not load SentenceTransformer ({e}). Falling back to TF-IDF cosine similarity.")
            _ST_MODEL = False
    return _ST_MODEL

def compute_semantic_similarity(jd_text: str, resume_text: str) -> float:
    """
    Calculate semantic similarity score (0.0 to 100.0) between Job Description and Resume.
    Uses SentenceTransformer embeddings if available, otherwise TF-IDF + Cosine Similarity.
    """
    if not jd_text.strip() or not resume_text.strip():
        return 0.0

    st_model = get_sentence_transformer()
    
    if st_model:
        try:
            embeddings = st_model.encode([jd_text, resume_text])
            sim = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            # Clip between 0 and 1 and scale to 100
            score = max(0.0, min(100.0, float(sim) * 100.0))
            return round(score, 2)
        except Exception as e:
            logger.error(f"Error during SentenceTransformer encoding: {e}")

    # Fallback to TF-IDF Cosine Similarity
    try:
        vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([jd_text, resume_text])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        score = max(0.0, min(100.0, float(sim) * 100.0))
        return round(score, 2)
    except Exception as e:
        logger.error(f"Error computing TF-IDF similarity: {e}")
        return 50.0

def compute_skill_match(jd_skills: list, candidate_skills: list) -> dict:
    """
    Computes matched skills, missing skills, extra skills, and skill match percentage.
    """
    jd_set = set([s.lower() for s in jd_skills])
    cand_set = set([s.lower() for s in candidate_skills])
    
    matched = list(jd_set.intersection(cand_set))
    missing = list(jd_set.difference(cand_set))
    extra = list(cand_set.difference(jd_set))
    
    if not jd_set:
        skill_score = 100.0 if candidate_skills else 50.0
    else:
        # Weighted skill score: ratio of matched skills
        ratio = len(matched) / len(jd_set)
        skill_score = min(100.0, ratio * 100.0)
        
    return {
        'matched_skills': sorted([s.title() for s in matched]),
        'missing_skills': sorted([s.title() for s in missing]),
        'extra_skills': sorted([s.title() for s in extra]),
        'skill_score': round(skill_score, 2)
    }

def compute_experience_score(min_exp: float, candidate_exp: float) -> float:
    """
    Compute experience match score (0 to 100).
    """
    if min_exp <= 0:
        return 100.0
    if candidate_exp >= min_exp:
        return 100.0
    
    # Partial score based on proportion of required experience
    score = (candidate_exp / min_exp) * 100.0
    return round(max(0.0, min(100.0, score)), 2)

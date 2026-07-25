import os
import logging
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.models import db
from app.models.job import JobPosting
from app.models.candidate import CandidateEvaluation
from app.services.parser import parse_file
from app.services.evaluator import evaluate_candidate_against_job

logger = logging.getLogger(__name__)
api_bp = Blueprint('api', __name__)

def allowed_file(filename):
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf', 'docx', 'doc', 'txt'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed

@api_bp.route('/upload_resumes', methods=['POST'])
def upload_resumes():
    """
    Batch Upload and Evaluate Resumes against a Job Posting.
    """
    job_id = request.form.get('job_id', type=int)
    if not job_id:
        return jsonify({'error': 'job_id parameter is required'}), 400
        
    job = db.session.get(JobPosting, job_id)
    if not job:
        return jsonify({'error': f'JobPosting with id {job_id} not found'}), 404
        
    files = request.files.getlist('resumes')
    if not files or len(files) == 0 or files[0].filename == '':
        return jsonify({'error': 'No resume files uploaded'}), 400
        
    results = []
    errors = []
    
    upload_folder = current_app.config['UPLOAD_FOLDER']
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(upload_folder, filename)
            file.save(file_path)
            
            try:
                # 1. Parse text from file
                raw_text = parse_file(file_path)
                if not raw_text.strip():
                    errors.append({'filename': filename, 'error': 'Could not extract readable text.'})
                    continue
                    
                # 2. Evaluate candidate against Job Description
                eval_data = evaluate_candidate_against_job(raw_text, filename, job)
                
                # 3. Save to database
                candidate_eval = CandidateEvaluation(**eval_data)
                db.session.add(candidate_eval)
                db.session.commit()
                
                results.append(candidate_eval.to_dict())
                
            except Exception as e:
                db.session.rollback()
                logger.error(f"Failed to process resume {filename}: {e}", exc_info=True)
                errors.append({'filename': filename, 'error': str(e)})
        else:
            errors.append({'filename': file.filename, 'error': 'Unsupported file extension.'})
            
    return jsonify({
        'message': f'Successfully processed {len(results)} resumes.',
        'processed_count': len(results),
        'results': results,
        'errors': errors
    }), 200

@api_bp.route('/candidates', methods=['GET'])
def get_candidates():
    """
    Fetch candidates for a job with optional filter and sort parameters.
    Query params: job_id, recommendation, search, sort_by (overall, semantic, skill, exp)
    """
    job_id = request.args.get('job_id', type=int)
    recommendation = request.args.get('recommendation', '').strip()
    search = request.args.get('search', '').strip()
    sort_by = request.args.get('sort_by', 'overall').strip()
    
    query = CandidateEvaluation.query
    if job_id:
        query = query.filter_by(job_id=job_id)
        
    if recommendation:
        query = query.filter_by(hiring_recommendation=recommendation)
        
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (CandidateEvaluation.candidate_name.ilike(search_pattern)) |
            (CandidateEvaluation.email.ilike(search_pattern)) |
            (CandidateEvaluation.parsed_skills.ilike(search_pattern))
        )
        
    if sort_by == 'semantic':
        query = query.order_by(CandidateEvaluation.semantic_score.desc())
    elif sort_by == 'skill':
        query = query.order_by(CandidateEvaluation.skill_score.desc())
    elif sort_by == 'experience':
        query = query.order_by(CandidateEvaluation.experience_years.desc())
    else:
        query = query.order_by(CandidateEvaluation.overall_score.desc())
        
    evaluations = query.all()
    return jsonify({
        'candidates': [e.to_dict() for e in evaluations],
        'total': len(evaluations)
    })

@api_bp.route('/candidate/<int:eval_id>', methods=['DELETE'])
def delete_candidate(eval_id):
    """Delete candidate evaluation record."""
    evaluation = CandidateEvaluation.query.get_or_404(eval_id)
    db.session.delete(evaluation)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Candidate record deleted successfully.'})

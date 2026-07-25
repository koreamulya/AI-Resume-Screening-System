from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models.job import JobPosting
from app.models.candidate import CandidateEvaluation

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def dashboard():
    """Render main HR Dashboard & Candidate Leaderboard."""
    selected_job_id = request.args.get('job_id', type=int)
    
    jobs = JobPosting.query.order_by(JobPosting.created_at.desc()).all()
    
    if not jobs:
        return redirect(url_for('jobs.manage'))
        
    if not selected_job_id:
        active_job = jobs[0]
    else:
        active_job = JobPosting.query.get_or_404(selected_job_id)
        
    evaluations = CandidateEvaluation.query.filter_by(job_id=active_job.id)\
        .order_by(CandidateEvaluation.overall_score.desc()).all()
        
    # Calculate summary metrics for dashboard widgets
    total_candidates = len(evaluations)
    strong_hires = sum(1 for e in evaluations if e.hiring_recommendation == 'Strong Hire')
    hires = sum(1 for e in evaluations if e.hiring_recommendation == 'Hire')
    avg_score = round(sum(e.overall_score for e in evaluations) / total_candidates, 1) if total_candidates > 0 else 0.0

    return render_template(
        'dashboard.html',
        jobs=jobs,
        active_job=active_job,
        evaluations=evaluations,
        total_candidates=total_candidates,
        strong_hires=strong_hires,
        hires=hires,
        avg_score=avg_score
    )

@main_bp.route('/candidate/<int:eval_id>')
def candidate_detail(eval_id):
    """Render full Candidate Scorecard & AI Explanation page."""
    evaluation = CandidateEvaluation.query.get_or_404(eval_id)
    job = JobPosting.query.get(evaluation.job_id)
    return render_template('candidate_detail.html', evaluation=evaluation, job=job)

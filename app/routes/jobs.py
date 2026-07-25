import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from app.models import db
from app.models.job import JobPosting
from app.services.parser import parse_file
from app.services.extractor import extract_skills

jobs_bp = Blueprint('jobs', __name__)

@jobs_bp.route('/manage', methods=['GET', 'POST'])
def manage():
    """Create a new Job Posting or list existing Job Descriptions."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        department = request.form.get('department', 'Engineering').strip()
        min_experience = float(request.form.get('min_experience', 0.0))
        education_level = request.form.get('education_level', "Bachelor's").strip()
        description = request.form.get('description', '').strip()
        
        # Check if file upload was provided for Job Description
        jd_file = request.files.get('jd_file')
        if jd_file and jd_file.filename != '':
            filename = secure_filename(jd_file.filename)
            temp_path = os.path.join('uploads', filename)
            jd_file.save(temp_path)
            try:
                file_text = parse_file(temp_path)
                if file_text:
                    description += "\n\n" + file_text
            except Exception as e:
                flash(f"Warning: Failed to extract text from uploaded JD file: {e}", "warning")
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                    
        if not title or not description:
            flash("Job Title and Description are required.", "danger")
            return redirect(url_for('jobs.manage'))
            
        # Automatically extract skills from job description text
        extracted_jd_skills = extract_skills(description)
        
        job = JobPosting(
            title=title,
            department=department,
            description=description,
            required_skills=extracted_jd_skills,
            min_experience=min_experience,
            education_level=education_level
        )
        db.session.add(job)
        db.session.commit()
        
        flash(f"Job Posting '{title}' created successfully!", "success")
        return redirect(url_for('main.dashboard', job_id=job.id))
        
    jobs = JobPosting.query.order_by(JobPosting.created_at.desc()).all()
    return render_template('job_manage.html', jobs=jobs)

@jobs_bp.route('/delete/<int:job_id>', methods=['POST'])
def delete_job(job_id):
    """Delete a Job Posting and all its candidate evaluations."""
    job = JobPosting.query.get_or_404(job_id)
    title = job.title
    db.session.delete(job)
    db.session.commit()
    flash(f"Job Posting '{title}' deleted.", "info")
    return redirect(url_for('main.dashboard'))

/* ==========================================================================
   ResuMatch AI - Main Interactivity & Batch Upload JS
   ========================================================================== */

let selectedFiles = [];

function openUploadModal() {
    const modal = document.getElementById('uploadModal');
    if (modal) modal.classList.add('open');
}

function closeUploadModal() {
    const modal = document.getElementById('uploadModal');
    if (modal) modal.classList.remove('open');
    selectedFiles = [];
    renderFileList();
}

function handleFileSelect(files) {
    for (let i = 0; i < files.length; i++) {
        selectedFiles.push(files[i]);
    }
    renderFileList();
}

function renderFileList() {
    const container = document.getElementById('fileListContainer');
    if (!container) return;
    container.innerHTML = '';
    
    selectedFiles.forEach((file, index) => {
        const item = document.createElement('div');
        item.className = 'selected-file-item';
        item.innerHTML = `
            <span><i class="fa-solid fa-file-lines text-emerald"></i> ${file.name} (${(file.size / 1024).toFixed(1)} KB)</span>
            <button type="button" class="btn-icon btn-icon-danger" onclick="removeSelectedFile(${index})">&times;</button>
        `;
        container.appendChild(item);
    });
}

function removeSelectedFile(index) {
    selectedFiles.splice(index, 1);
    renderFileList();
}

// Setup Drag & Drop handlers
document.addEventListener('DOMContentLoaded', () => {
    const dropzone = document.getElementById('dropzone');
    if (dropzone) {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropzone.addEventListener(eventName, () => dropzone.classList.add('dragover'), false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, () => dropzone.classList.remove('dragover'), false);
        });

        dropzone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            handleFileSelect(files);
        }, false);
    }

    // Batch Upload Form Submit Handler
    const form = document.getElementById('batchUploadForm');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            if (selectedFiles.length === 0) {
                alert('Please select at least one resume file to evaluate.');
                return;
            }

            const formData = new FormData();
            formData.append('job_id', form.querySelector('[name="job_id"]').value);
            selectedFiles.forEach(file => {
                formData.append('resumes', file);
            });

            const submitBtn = document.getElementById('submitUploadBtn');
            const progressContainer = document.getElementById('uploadProgress');
            const progressBar = document.getElementById('uploadProgressBar');
            const statusText = document.getElementById('uploadStatusText');

            submitBtn.disabled = true;
            progressContainer.style.display = 'block';
            progressBar.style.width = '30%';
            statusText.innerText = 'Extracting text and calculating NLP embeddings...';

            try {
                const response = await fetch('/api/upload_resumes', {
                    method: 'POST',
                    body: formData
                });
                
                progressBar.style.width = '80%';
                const result = await response.json();

                if (response.ok && result.processed_count > 0) {
                    progressBar.style.width = '100%';
                    statusText.innerText = `Evaluated ${result.processed_count} resumes! Reloading leaderboard...`;
                    setTimeout(() => {
                        window.location.reload();
                    }, 600);
                } else {
                    let msg = result.error || 'Failed to process resumes.';
                    if (result.errors && result.errors.length > 0) {
                        msg += '\n\nDetails:\n' + result.errors.map(e => `• ${e.filename}: ${e.error}`).join('\n');
                    }
                    alert(msg);
                    submitBtn.disabled = false;
                    progressContainer.style.display = 'none';
                }
            } catch (err) {
                console.error(err);
                alert('Upload error: ' + (err.message || 'Server connection failed.'));
                submitBtn.disabled = false;
                progressContainer.style.display = 'none';
            }
        });
    }
});

// Delete Candidate Handler
async function deleteCandidate(evalId, candidateName) {
    if (!confirm(`Are you sure you want to delete evaluation records for ${candidateName}?`)) {
        return;
    }

    try {
        const response = await fetch(`/api/candidate/${evalId}`, {
            method: 'DELETE'
        });
        const result = await response.json();
        if (response.ok) {
            window.location.reload();
        } else {
            alert('Failed to delete candidate: ' + result.error);
        }
    } catch (err) {
        console.error(err);
        alert('Server communication error.');
    }
}

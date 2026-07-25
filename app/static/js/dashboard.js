/* ==========================================================================
   ResuMatch AI - Dashboard Charts & Table Filtering
   ========================================================================== */

function initDashboardCharts(data) {
    // 1. Hiring Recommendation Doughnut Chart
    const ctxRec = document.getElementById('recommendationChart');
    if (ctxRec) {
        new Chart(ctxRec, {
            type: 'doughnut',
            data: {
                labels: ['Strong Hire', 'Hire', 'Consider', 'Reject'],
                datasets: [{
                    data: [data.strongHires, data.hires, data.consider, data.reject],
                    backgroundColor: [
                        '#10b981', // Emerald
                        '#14b8a6', // Teal
                        '#f59e0b', // Amber
                        '#f43f5e'  # Rose
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: '#9ca3af', font: { family: 'Inter', size: 12 } }
                    }
                },
                cutout: '70%'
            }
        });
    }

    // 2. Candidate Scores Breakdown Bar Chart
    const ctxScores = document.getElementById('scoresComparisonChart');
    if (ctxScores && data.candidates && data.candidates.length > 0) {
        const labels = data.candidates.map(c => c.name);
        const overallScores = data.candidates.map(c => c.overall);
        const semanticScores = data.candidates.map(c => c.semantic);
        const skillScores = data.candidates.map(c => c.skill);

        new Chart(ctxScores, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Overall Match',
                        data: overallScores,
                        backgroundColor: '#6366f1',
                        borderRadius: 4
                    },
                    {
                        label: 'Semantic Similarity',
                        data: semanticScores,
                        backgroundColor: '#a855f7',
                        borderRadius: 4
                    },
                    {
                        label: 'Skill Score',
                        data: skillScores,
                        backgroundColor: '#10b981',
                        borderRadius: 4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { ticks: { color: '#9ca3af' }, grid: { display: false } },
                    y: { ticks: { color: '#9ca3af' }, grid: { color: 'rgba(255,255,255,0.05)' }, min: 0, max: 100 }
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { color: '#9ca3af', font: { family: 'Inter', size: 11 } }
                    }
                }
            }
        });
    }
}

// Filter Leaderboard Table by Keyword and Recommendation
function filterLeaderboard() {
    const searchVal = document.getElementById('candidateSearch').value.toLowerCase();
    const recVal = document.getElementById('filterRecommendation').value;
    const rows = document.querySelectorAll('#leaderboardTable tbody .candidate-row');

    rows.forEach(row => {
        const name = row.getAttribute('data-name') || '';
        const skills = row.getAttribute('data-skills') || '';
        const rec = row.getAttribute('data-rec') || '';

        const matchesSearch = name.includes(searchVal) || skills.includes(searchVal);
        const matchesRec = (recVal === 'ALL' || rec === recVal);

        if (matchesSearch && matchesRec) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

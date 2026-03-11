/**
 * instructor_dynamic.js
 * Fetches real ADWIN drift alerts and student interactions from the backend
 * and dynamically populates the instructor dashboard.
 */

document.addEventListener('DOMContentLoaded', () => {
    
    // 1. Role Verification & Branding injection
    const user = LearnGuardDB.getCurrentUser();
    if (!user || user.role !== 'instructor') {
        window.location.href = 'index.html';
        return;
    }
    
    const brandingTokens = document.querySelectorAll('.branding-text span');
    brandingTokens.forEach(span => span.innerText = 'Instructor');
    
    const signOutBtn = document.querySelector('.sign-in-btn');
    if (signOutBtn) {
        signOutBtn.addEventListener('click', () => {
            LearnGuardDB.logout();
            window.location.href = 'index.html';
        });
    }

    // 2. Fetch and render Live Drift Alerts from Backend
    const API_BASE = 'http://127.0.0.1:8000';
    
    async function fetchAlerts() {
        try {
            const res = await fetch(`${API_BASE}/alerts`);
            if(!res.ok) throw new Error("Failed to fetch");
            const alerts = await res.json();
            
            renderDashboard(alerts);
        } catch(e) {
            console.error(e);
            console.log("Backend offline, displaying empty state.");
            renderDashboard([]);
        }
    }

    function renderDashboard(alerts) {
        // Update top Hero Card #3
        const alertTag = document.querySelector('.sale-value');
        if(alertTag) alertTag.innerText = alerts.length;

        const container = document.getElementById('instructor-roster-grid');
        if(!container) return;
        
        container.innerHTML = '';
        
        if(alerts.length === 0) {
            container.innerHTML = '<div style="padding:20px; color:#666;">No concept drift alerts detected across all students. The learning environment is stable.</div>';
            return;
        }

        // De-duplicate by student (show the most recent alert score)
        const studentLatestMap = {};
        alerts.forEach(alert => {
            if(!studentLatestMap[alert.student_id] || new Date(alert.timestamp) > new Date(studentLatestMap[alert.student_id].timestamp)) {
                studentLatestMap[alert.student_id] = alert;
            }
        });

        Object.values(studentLatestMap).forEach((alert, index) => {
            const shortName = alert.student_id.split('@')[0];
            const dateStr = new Date(alert.timestamp).toLocaleDateString();
            const score = alert.drift_score.toFixed(2);
            
            let severityClass = 'warning';
            let badgeText = 'DRIFTING';
            let scoreClass = 'score-monitor';
            
            if (alert.drift_score > 0.7) {
                severityClass = 'critical';
                badgeText = 'AT RISK';
                scoreClass = 'score-alert';
            }
            
            const silNum = (index % 4) + 1;

            const html = `
                <div class="student-item student-link" data-student-id="${alert.student_id}" onclick="window.location.href='instructor_student_dashboard.html?student_id=${alert.student_id}'">
                    <div class="student-portrait bg-dark-${silNum}">
                        <div class="status-indicator ${severityClass}"></div>
                        <div class="avatar-placeholder silhouette-${silNum}"></div>
                        <span class="badge early-access">${badgeText}</span>
                    </div>
                    <div class="student-info">
                        <span class="student-date">${dateStr}</span>
                        <span class="student-name" title="${alert.student_id}">${shortName}</span>
                        <div class="score-badge ${scoreClass}">Concept Drift: ${score}</div>
                        <div style="font-size:10px; color:#888; margin-top:5px;">Topic: ${alert.topic}</div>
                    </div>
                </div>
            `;
            container.innerHTML += html;
        });
    }

    // 3. Detailed Student Modal Logic
    window.openStudentModal = async function(studentId, driftScore) {
        const modal = document.getElementById('student-detail-modal');
        if(!modal) return;
        
        modal.style.display = 'flex';
        
        // Reset UI with placeholders
        document.getElementById('modal-student-name').innerText = studentId.split('@')[0];
        document.getElementById('modal-drift-score').innerText = driftScore.toFixed(2);
        
        const recommendation = document.getElementById('modal-recommendation');
        if (driftScore > 0.6) {
            recommendation.innerText = "Schedule Immediate 1-on-1 Review";
            recommendation.style.color = "var(--accent-red)";
        } else if (driftScore > 0.3) {
            recommendation.innerText = "Monitor Behavioral Patterns";
            recommendation.style.color = "#f39c12";
        } else {
            recommendation.innerText = "Maintain Current Learning Track";
            recommendation.style.color = "var(--accent-green)";
        }

        try {
            const res = await fetch(`${API_BASE}/student/${studentId}/stats`);
            if(!res.ok) throw new Error("Failed stats");
            const stats = await res.json();
            
            // Calculate real metrics
            const totalAccuracy = (stats.filter(s => s.correct).length / stats.length * 100) || 0;
            const totalTime = stats.reduce((acc, s) => acc + s.time_taken, 0);
            const distinctTopics = new Set(stats.map(s => s.topic)).size;
            
            // Populate Modal
            document.getElementById('modal-mastery').innerText = `${totalAccuracy.toFixed(0)}%`;
            document.getElementById('modal-mastery-bar').style.width = `${totalAccuracy}%`;
            
            const timeVal = document.querySelector('.m-metric .m-val');
            if(timeVal) timeVal.innerText = totalTime.toLocaleString();
            document.getElementById('modal-time-bar').style.width = `${Math.min(100, (totalTime/5000)*100)}%`;
            
            // Mock attendance based on interaction dates
            const activeDays = new Set(stats.map(s => new Date(s.timestamp).toDateString())).size;
            const attendanceNum = document.querySelector('.attendance-card .m-big-num') || {innerText: ''}; // Placeholder selector fix
            // Re-selecting by structure
            const bigNums = document.querySelectorAll('.m-big-num');
            bigNums[1].innerText = activeDays; // Attendance index
            document.getElementById('modal-attendance-bar').style.width = `${(activeDays/10)*100}%`;
            
            bigNums[2].innerText = distinctTopics; // Patterns/Topics index
            document.getElementById('modal-patterns-bar').style.width = `${(distinctTopics/5)*100}%`;
            
            bigNums[3].innerText = stats.length; // Raw interaction count at Accuracy position
            document.getElementById('modal-accuracy-bar').style.width = `${(stats.length/30)*100}%`;

        } catch(e) {
            console.error("Detail fetch error", e);
        }
    }

    // Initialize View
    fetchAlerts();

    setInterval(fetchAlerts, 10000);
});

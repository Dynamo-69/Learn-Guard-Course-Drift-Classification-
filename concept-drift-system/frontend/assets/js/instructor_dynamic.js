/**
 * instructor_dynamic.js
 * Fetches real ADWIN drift alerts and student interactions from the backend
 * and dynamically populates the instructor dashboard.
 */

document.addEventListener('DOMContentLoaded', () => {
    
    // 1. Role Verification & Branding injection
    const user = LearnGuardDB.getCurrentUser();
    if (!user || user.role !== 'instructor') {
        window.location.href = 'login.html';
        return;
    }
    
    const brandingTokens = document.querySelectorAll('.branding-text span');
    brandingTokens.forEach(span => span.innerText = 'Instructor');
    
    const signOutBtn = document.querySelector('.sign-in-btn');
    if (signOutBtn) {
        signOutBtn.addEventListener('click', () => {
            LearnGuardDB.logout();
            window.location.href = 'login.html';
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
        // Find total distinct students who drifted
        const driftedStudents = new Set(alerts.map(a => a.student_id));
        
        // Update top Hero Card #3
        const alertTag = document.querySelector('.sale-value');
        if(alertTag) alertTag.innerText = alerts.length;

        // Render roster track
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
            
            // Determine severity UI
            let severityClass = 'warning';
            let badgeText = 'DRIFTING';
            let scoreClass = 'score-monitor';
            
            if (alert.drift_score > 0.7) {
                severityClass = 'critical';
                badgeText = 'AT RISK';
                scoreClass = 'score-alert';
            }
            
            // Cycle through abstract silhouette placeholders (1 to 4) dynamically
            const silNum = (index % 4) + 1;

            const html = `
                <div class="student-item student-link" data-student-id="${alert.student_id}">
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

    // Initialize View
    fetchAlerts();

    // Auto-refresh every 10 seconds
    setInterval(fetchAlerts, 10000);
});

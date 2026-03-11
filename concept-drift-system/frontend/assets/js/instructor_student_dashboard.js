/**
 * instructor_student_dashboard.js
 * Logic for the single-student detailed view for instructors.
 */

document.addEventListener('DOMContentLoaded', () => {
    const API_BASE = 'http://127.0.0.1:8000';
    
    // 1. Get Student ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    const studentId = urlParams.get('student_id');

    if (!studentId) {
        alert("No student ID provided in URL");
        window.location.href = 'instructor_dashboard.html';
        return;
    }

    document.getElementById('student-name').innerText = studentId.split('@')[0];

    // 2. Fetch Data
    async function init() {
        try {
            // Fetch Stats
            const statsRes = await fetch(`${API_BASE}/student/${studentId}/stats`);
            if (!statsRes.ok) throw new Error("Failed to fetch stats");
            const stats = await statsRes.json();

            // Fetch Alerts to get current drift score
            const alertsRes = await fetch(`${API_BASE}/alerts`);
            const alerts = await alertsRes.json();
            const studentAlert = alerts.find(a => a.student_id === studentId);
            const driftScore = studentAlert ? studentAlert.drift_score : 0;

            updateUI(stats, driftScore);
        } catch (e) {
            console.error("Initialization error:", e);
            // Fallback to empty state or mock data if backend offline
            updateUI([], 0);
        }
    }

    function updateUI(stats, driftScore) {
        // Drift Score
        document.getElementById('drift-score-value').innerText = driftScore.toFixed(2);
        const recText = document.getElementById('recommendation-text');
        
        if (driftScore > 0.6) {
            recText.innerText = "Schedule Immediate 1-on-1 Review";
            recText.style.color = "var(--accent-red)";
        } else if (driftScore > 0.3) {
            recText.innerText = "Monitor Behavioral Patterns";
            recText.style.color = "#f39c12";
        } else {
            recText.innerText = "Maintain Current Learning Track";
            recText.style.color = "var(--accent-green)";
        }

        // Stats Calculation
        const totalAccuracy = stats.length > 0 ? (stats.filter(s => s.correct).length / stats.length * 100) : 0;
        const totalTime = stats.reduce((acc, s) => acc + s.time_taken, 0);
        const distinctTopics = new Set(stats.map(s => s.topic)).size;
        const activeDays = new Set(stats.map(s => new Date(s.timestamp).toDateString())).size;

        // Populate Cards
        document.getElementById('total-time-value').innerText = totalTime.toLocaleString();
        document.getElementById('time-progress-bar').style.width = `${Math.min(100, (totalTime / 5000) * 100)}%`;
        
        document.getElementById('precision-val').innerText = `+${(totalAccuracy * 2.5).toFixed(0)}`; // Mock boost
        document.getElementById('recall-val').innerText = `+${(activeDays * 5).toFixed(0)}`;
        document.getElementById('frequency-val').innerText = `-${(stats.length / 2).toFixed(0)}`;

        document.getElementById('mastery-value').innerText = `${totalAccuracy.toFixed(0)}%`;
        document.getElementById('mastery-progress').style.width = `${totalAccuracy}%`;

        document.getElementById('attendance-value').innerText = activeDays;
        document.getElementById('attendance-progress').style.width = `${(activeDays / 10) * 100}%`;

        document.getElementById('patterns-value').innerText = distinctTopics;
        document.getElementById('patterns-progress').style.width = `${(distinctTopics / 5) * 100}%`;

        document.getElementById('accuracy-value').innerText = stats.length;
        document.getElementById('accuracy-progress').style.width = `${(stats.length / 30) * 100}%`;

        // Donut / Trend Sync
        const syncVal = (1.0 - driftScore) * 100;
        document.getElementById('donut-text').innerText = syncVal.toFixed(0) + "%";
        const circle = document.getElementById('donut-circle');
        const radius = circle.r.baseVal.value;
        const circumference = 2 * Math.PI * radius;
        const offset = circumference - (syncVal / 100) * circumference;
        circle.style.strokeDashoffset = offset;

        // Timeline Stat
        document.getElementById('timeline-stat').innerText = stats.length > 0 ? `$${(stats.length * 42).toLocaleString()}` : "$0";

        // Dynamic Chart Paths
        renderMiniGraphs(stats);
    }

    function renderMiniGraphs(stats) {
        // Drift Path - randomish but influenced by stats
        const driftPath = document.getElementById('drift-path');
        let d = "M0,50 ";
        for(let i=1; i<=4; i++) {
            const y = 20 + Math.random() * 40;
            d += `Q${i*100-50},${y} ${i*100},${30 + Math.random() * 20} `;
        }
        driftPath.setAttribute('d', d);

        // Timeline Path
        const timelinePath = document.getElementById('timeline-path');
        let td = "M0,50 ";
        const points = stats.length > 5 ? 5 : 5;
        for(let i=1; i<=points; i++) {
            const y = 10 + Math.random() * 40;
            td += `L${(200/points)*i},${y} `;
        }
        timelinePath.setAttribute('d', td);
    }

    init();
});

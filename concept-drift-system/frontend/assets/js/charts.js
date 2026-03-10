document.addEventListener('DOMContentLoaded', () => {
    // Get student ID from URL
    const urlParams = new URLSearchParams(window.location.search);
    const studentId = urlParams.get('id');
    
    // Set mock student name based on ID
    const nameDisplay = document.getElementById('student-name-display');
    if (studentId) {
        const mockNames = {
            '101': 'Alex M. - Performance Overview',
            '102': 'Sarah J. - Performance Overview',
            '103': 'David K. - Performance Overview',
            '104': 'Emily R. - Performance Overview',
            '1': 'Critical Needs Roster'
        };
        nameDisplay.textContent = mockNames[studentId] || `Student #${studentId} - Performance Overview`;
    }

    // Chart Defaults
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.color = '#a0aec0';
    Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(45, 55, 72, 0.9)';

    // Common options
    const noLegendOptions = { plugins: { legend: { display: false } }, responsive: true, maintainAspectRatio: false };

    // 1. Top Bar Chart (Activity)
    const ctxBar = document.getElementById('barChart').getContext('2d');
    new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20'],
            datasets: [{
                label: 'Interactions',
                data: [400, 300, 500, 200, 350, 450, 600, 300, 400, 350, 250, 300, 550, 650, 500, 700, 450, 300, 400, 500],
                backgroundColor: '#3182ce',
                borderRadius: 2
            }]
        },
        options: {
            ...noLegendOptions,
            scales: {
                y: { beginAtZero: true, grid: { color: '#e2e8f0', drawBorder: false } },
                x: { grid: { display: false, drawBorder: false } }
            }
        }
    });

    // 2. Middle Line Chart (Performance Trend)
    const ctxLine = document.getElementById('lineChart').getContext('2d');
    new Chart(ctxLine, {
        type: 'line',
        data: {
            // Jan to Dec basically
            labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            datasets: [
                {
                    label: 'Knowledge',
                    data: [30, 50, 40, 60, 55, 70, 65, 80, 75, 90, 85, 95],
                    borderColor: '#3182ce',
                    backgroundColor: 'rgba(49, 130, 206, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    pointBackgroundColor: '#fff',
                    pointBorderColor: '#3182ce',
                    pointBorderWidth: 2,
                    pointRadius: 4
                },
                {
                    label: 'Speed',
                    data: [40, 30, 50, 40, 60, 80, 50, 60, 55, 70, 65, 80],
                    borderColor: '#e53e3e',
                    borderWidth: 2,
                    tension: 0.4,
                    pointBackgroundColor: '#fff',
                    pointBorderColor: '#e53e3e',
                    pointBorderWidth: 2,
                    pointRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', align: 'center', labels: { usePointStyle: true, boxWidth: 6 } }
            },
            scales: {
                y: { grid: { color: '#e2e8f0', drawBorder: false } },
                x: { grid: { color: '#e2e8f0', drawBorder: false } }
            }
        }
    });

    // 3. Circular Doughnuts
    const createDoughnut = (id, percent, color, bg) => {
        new Chart(document.getElementById(id).getContext('2d'), {
            type: 'doughnut',
            data: {
                datasets: [{
                    data: [percent, 100 - percent],
                    backgroundColor: [color, bg],
                    borderWidth: 0,
                    borderRadius: [{outerStart: 5, outerEnd: 5, innerStart: 5, innerEnd: 5}, 0]
                }]
            },
            options: {
                cutout: '75%',
                responsive: false,
                plugins: { tooltip: { enabled: false }, legend: { display: false } },
                animation: { animateRotate: true, animateScale: false }
            }
        });
    };

    createDoughnut('doughnut1', 75, '#3182ce', '#ebf4ff'); // Blue
    createDoughnut('doughnut2', 50, '#e53e3e', '#fff5f5'); // Red
    createDoughnut('doughnut3', 25, '#38a169', '#f0fff4'); // Green
    createDoughnut('doughnut4', 100, '#d69e2e', '#fffff0'); // Yellow

    // 4. Mini Bar Chart Config
    const ctxMiniBar = document.getElementById('miniBarChart').getContext('2d');
    new Chart(ctxMiniBar, {
        type: 'bar',
        data: {
            labels: ['1', '2', '3', '4', '5', '6', '7', '8'],
            datasets: [
                {
                    data: [30, 40, 20, 50, 60, 40, 70, 50],
                    backgroundColor: '#e53e3e',
                    barPercentage: 0.6
                },
                {
                    data: [50, 20, 40, 30, 40, 60, 30, 40],
                    backgroundColor: '#3182ce',
                    barPercentage: 0.6
                }
            ]
        },
        options: {
            ...noLegendOptions,
            scales: {
                y: { display: false },
                x: { display: false }
            }
        }
    });

    // 5. Bottom Pie Charts
    const createExpenseChart = (id, type, data, colors) => {
        new Chart(document.getElementById(id).getContext('2d'), {
            type: type,
            data: {
                datasets: [{
                    data: data,
                    backgroundColor: colors,
                    borderWidth: 0
                }]
            },
            options: {
                cutout: type === 'doughnut' ? '75%' : '0%',
                responsive: false,
                plugins: { legend: { display: false } }
            }
        });
    };

    createExpenseChart('expenseChart', 'doughnut', [30, 20, 25, 25], ['#3182ce', '#e53e3e', '#38a169', '#d69e2e']);
    createExpenseChart('revenueChart', 'pie', [40, 20, 15, 25], ['#38a169', '#3182ce', '#e53e3e', '#d69e2e']);
});

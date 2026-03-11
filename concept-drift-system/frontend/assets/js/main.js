document.addEventListener('DOMContentLoaded', () => {
    // Handle student card clicks
    const studentLinks = document.querySelectorAll('.student-link');
    
    studentLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            const studentId = link.getAttribute('data-student-id');
            // Navigate to the student dashboard for instructors
            window.location.href = `instructor_student_dashboard.html?student_id=${studentId}`;
        });
    });

    // Handle filter buttons in roster section
    const filterBtns = document.querySelectorAll('.filter-btn');
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            // Remove active class from all
            filterBtns.forEach(b => b.classList.remove('active'));
            // Add to clicked
            btn.classList.add('active');
            
            // In a real app we'd filter the grid here. 
            // For UI demo, we could add a quick animation class
            const grid = document.querySelector('.roster-grid');
            grid.style.opacity = '0';
            setTimeout(() => {
                grid.style.opacity = '1';
                grid.style.transition = 'opacity 0.3s ease-in';
            }, 300);
        });
    });
});

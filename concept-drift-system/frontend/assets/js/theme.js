// Immediate theme application to prevent flash
(function() {
    const savedTheme = localStorage.getItem('app-theme');
    const isTeacher = window.location.pathname.includes('instructor_dashboard.html') || 
                      window.location.pathname.includes('instructor_student_dashboard.html') || 
                      window.location.pathname.endsWith('/');
    const defaultTheme = isTeacher ? 'dark' : 'light';
    const themeToApply = savedTheme || defaultTheme;
    
    if (themeToApply === 'dark') {
        if (!isTeacher) document.documentElement.classList.add('dark-mode');
    } else {
        if (isTeacher) document.documentElement.classList.add('light-mode');
    }
})();

document.addEventListener('DOMContentLoaded', () => {
    const themeBtn = document.querySelector('.theme-toggle-btn');
    const isTeacher = window.location.pathname.includes('instructor_dashboard.html') || 
                      window.location.pathname.includes('instructor_student_dashboard.html') || 
                      window.location.pathname.endsWith('/');
    
    // SVG icons for sun and moon
    const moonIcon = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>`;
    const sunIcon = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>`;

    const updateIcon = (theme) => {
        if (themeBtn) {
            themeBtn.innerHTML = theme === 'dark' ? sunIcon : moonIcon;
            themeBtn.setAttribute('title', theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode');
        }
    }
    
    const currentTheme = localStorage.getItem('app-theme') || (isTeacher ? 'dark' : 'light');
    updateIcon(currentTheme);
    
    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const isDark = isTeacher ? !document.documentElement.classList.contains('light-mode') : document.documentElement.classList.contains('dark-mode');
            const newTheme = isDark ? 'light' : 'dark';
            localStorage.setItem('app-theme', newTheme);
            
            if (newTheme === 'dark') {
                if (isTeacher) document.documentElement.classList.remove('light-mode');
                else document.documentElement.classList.add('dark-mode');
            } else {
                if (isTeacher) document.documentElement.classList.add('light-mode');
                else document.documentElement.classList.remove('dark-mode');
            }
            
            updateIcon(newTheme);
            
            // Notify charts to update if necessary
            window.dispatchEvent(new Event('themeChanged'));
        });
    }
});

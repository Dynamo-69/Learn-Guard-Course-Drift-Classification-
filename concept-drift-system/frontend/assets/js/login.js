/**
 * Login State Machine
 * Handles the flow between Action Selection -> Role Selection -> Credentials Form
 */
const appState = {
    action: null, // 'login' or 'signup'
    role: null,   // 'student' or 'instructor'
    
    // UI Elements
    steps: {
        action: document.getElementById('step-action'),
        role: document.getElementById('step-role'),
        loginForm: document.getElementById('step-login-form'),
        signupForm: document.getElementById('step-signup-form')
    },

    // Transitions
    setAction(selectedAction) {
        this.action = selectedAction;
        this.showStep(this.steps.role);
    },

    setRole(selectedRole) {
        this.role = selectedRole;
        
        const branding = document.getElementById('login-branding');
        if (branding) {
            branding.innerHTML = selectedRole === 'student' ? 'Learn Guard <span>Student</span>' : 'Learn Guard <span>Instructor</span>';
        }

        if (this.action === 'login') {
            this.showStep(this.steps.loginForm);
            // Optional: update the title based on role
            this.steps.loginForm.querySelector('p.subtitle').innerText = `Sign in to your ${this.role} dashboard.`;
        } else {
            this.showStep(this.steps.signupForm);
            this.steps.signupForm.querySelector('p.subtitle').innerText = `Join as a new ${this.role} today.`;
        }
    },

    goBack(targetStepId) {
        const targetStep = document.getElementById(targetStepId);
        if (targetStepId === 'step-action') {
            this.action = null;
        } else if (targetStepId === 'step-role') {
            this.role = null;
            const branding = document.getElementById('login-branding');
            if (branding) branding.innerHTML = 'Learn Guard';
        }
        this.showStep(targetStep);
    },

    showStep(stepElement) {
        // Hide all steps
        Object.values(this.steps).forEach(step => {
            if (step) step.classList.remove('active');
        });
        
        // Show target step
        if (stepElement) {
            stepElement.classList.add('active');
        }
    },

    submitForm() {
        if (!this.role) {
            alert('Please select a role first!');
            return;
        }

        // We use the ID input for Email field and Password input
        let formContainer = this.action === 'login' ? this.steps.loginForm : this.steps.signupForm;
        let inputs = formContainer.querySelectorAll('input.form-input');
        
        let email = inputs[0].value;
        let password = inputs[this.action === 'login' ? 1 : 2].value;

        // Note: For signup we won't mock creation here for brevity, 
        // we'll just try to login with credentials and alert if failing.
        let success = window.LearnGuardDB.login(email, password, this.role);

        if (success) {
            if (this.role === 'student') {
                window.location.href = 'student_home.html';
            } else if (this.role === 'instructor') {
                window.location.href = 'instructor_dashboard.html';
            }
        } else {
            alert('Invalid credentials. Please use student@learnguard.com or instructor@learnguard.com with password123.');
        }
    }
};

// Expose to window for inline onclick handlers
window.appState = appState;

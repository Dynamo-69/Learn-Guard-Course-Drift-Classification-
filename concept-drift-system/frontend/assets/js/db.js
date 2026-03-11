/**
 * Shared LocalStorage Database
 * Simulates a backend data layer for courses and tests so that Instructors can add content 
 * and Students can see it instantly. 
 */

const DB_KEY = 'LearnGuard_Data_v2';

// Initial Seed Data
const defaultData = {
    users: [
        { email: 'student@learnguard.com', password: 'password123', role: 'student' },
        { email: 'instructor@learnguard.com', password: 'password123', role: 'instructor' }
    ],
    courses: [
        { id: 'c1', title: 'Upper Case Sequence', description: 'Master the sequence of English Capital Letters (A-Z).', gradient: 'gradient-purple' },
        { id: 'c2', title: 'Lower Case Sequence', description: 'Master the sequence of English Small Letters (a-z).', gradient: 'gradient-green' },
        { id: 'c3', title: 'Number Sequence', description: 'Master mathematical numerical sequences (1-100).', gradient: 'gradient-orange' }
    ],
    tests: [
        { 
            id: 't1', 
            courseId: 'c1', 
            title: 'Upper Case Test 1', 
            prompt: 'Which letter completes the sequence? A, B, _, D', 
            options: ['E', 'C', 'F', 'Z'],
            correctAnswer: 'C' 
        },
        { 
            id: 't2', 
            courseId: 'c2', 
            title: 'Lower Case Test 1', 
            prompt: 'Which letter completes the sequence? p, q, _, s', 
            options: ['r', 'a', 't', 'o'],
            correctAnswer: 'r' 
        },
        { 
            id: 't3', 
            courseId: 'c3', 
            title: 'Number Sequence Test 1', 
            prompt: 'Which number completes the sequence? 10, 11, _, 13', 
            options: ['15', '9', '12', '14'],
            correctAnswer: '12' 
        }
    ]
};

class Database {
    constructor() {
        this.data = this._loadData();
    }

    _loadData() {
        const stored = localStorage.getItem(DB_KEY);
        if (stored) {
            return JSON.parse(stored);
        } else {
            // First time load, save seed
            localStorage.setItem(DB_KEY, JSON.stringify(defaultData));
            return defaultData;
        }
    }

    _saveData() {
        localStorage.setItem(DB_KEY, JSON.stringify(this.data));
    }

    // --- Auth ---
    login(email, password, role) {
        const user = this.data.users.find(u => u.email === email && u.password === password && u.role === role);
        if (user) {
            localStorage.setItem('currentUser', JSON.stringify(user));
            return true;
        }
        return false;
    }

    getCurrentUser() {
        const user = localStorage.getItem('currentUser');
        return user ? JSON.parse(user) : null;
    }

    logout() {
        localStorage.removeItem('currentUser');
    }

    // --- Content Getters ---
    getCourses() {
        return this.data.courses;
    }

    getTests() {
        return this.data.tests;
    }

    getTestById(testId) {
        return this.data.tests.find(t => t.id === testId);
    }
    
    getCourseById(courseId) {
        return this.data.courses.find(c => c.id === courseId);
    }

    // --- Content Setters (For Instructor Portal) ---
    addCourse(title, description, gradient = 'gradient-teal') {
        const id = 'c' + (this.data.courses.length + 1) + '_' + Date.now();
        this.data.courses.push({ id, title, description, gradient });
        this._saveData();
        return id;
    }

    addTest(courseId, title, prompt, correctAnswer) {
        const id = 't' + (this.data.tests.length + 1) + '_' + Date.now();
        this.data.tests.push({ id, courseId, title, prompt, correctAnswer });
        this._saveData();
        return id;
    }
}

// Expose globally
window.LearnGuardDB = new Database();

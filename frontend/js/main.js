// API Base URL
const API_BASE = 'http://127.0.0.1:5000/api';

// Check Authentication
function checkAuth() {
    const user = localStorage.getItem('rockfall_user');
    // If not on login page and not authenticated, redirect to login
    if (!window.location.pathname.endsWith('index.html') && !user && window.location.pathname !== '/') {
        window.location.href = 'index.html';
    }
    
    // If on login page and authenticated, redirect to dashboard
    if (window.location.pathname.endsWith('index.html') && user) {
        window.location.href = 'dashboard.html';
    }
    
    return user ? JSON.parse(user) : null;
}

// Setup User Profile UI
function setupUserProfile() {
    const user = checkAuth();
    if (user) {
        const usernameEls = document.querySelectorAll('.user-name');
        usernameEls.forEach(el => el.textContent = user.username);
    }
    
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('rockfall_user');
            window.location.href = 'index.html';
        });
    }
}

// Fetch helper
async function fetchAPI(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json'
            },
            ...options
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.message || 'API Request Failed');
        }
        
        return data;
    } catch (error) {
        console.error(`API Error (${endpoint}):`, error);
        throw error;
    }
}

// Helper to format dates
function formatDate(dateStr) {
    if (!dateStr) return 'N/A';
    const date = new Date(dateStr);
    return date.toLocaleString();
}

// Helper to get badge class based on risk/status
function getBadgeClass(status) {
    status = status.toLowerCase();
    if (['low', 'normal', 'resolved'].includes(status)) return 'badge-success';
    if (['medium', 'warning'].includes(status)) return 'badge-warning';
    if (['high', 'danger', 'unresolved'].includes(status)) return 'badge-danger';
    return 'badge';
}

// Initialize common features
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setupUserProfile();
});

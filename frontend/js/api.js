const API_BASE_URL = 'http://localhost:5000/api';

/**
 * A wrapper around fetch to handle JSON and common options
 */
async function apiCall(endpoint, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
        },
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Something went wrong');
        }
        
        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// User state management
function setCurrentUser(user) {
    localStorage.setItem('eldercare_user', JSON.stringify(user));
}

function getCurrentUser() {
    const userStr = localStorage.getItem('eldercare_user');
    return userStr ? JSON.parse(userStr) : null;
}

function logout() {
    localStorage.removeItem('eldercare_user');
    window.location.href = 'index.html';
}

function checkAuth(roleRequired = null) {
    const user = getCurrentUser();
    if (!user) {
        window.location.href = 'login.html';
        return null;
    }
    if (roleRequired && user.role !== roleRequired) {
        window.location.href = 'index.html'; // Or show an error
        return null;
    }
    return user;
}

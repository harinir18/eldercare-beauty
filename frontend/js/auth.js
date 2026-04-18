document.addEventListener('DOMContentLoaded', () => {
    // If already logged in, redirect
    if (getCurrentUser()) {
        window.location.href = 'dashboard.html';
    }

    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const errorMsg = document.getElementById('error-msg');
    const successMsg = document.getElementById('success-msg');

    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        errorMsg.textContent = '';
        const email = document.getElementById('login-email').value;
        const password = document.getElementById('login-password').value;

        try {
            const data = await apiCall('/auth/login', 'POST', { email, password });
            setCurrentUser(data.user);
            window.location.href = 'dashboard.html';
        } catch (err) {
            errorMsg.textContent = err.message;
        }
    });

    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        errorMsg.textContent = '';
        successMsg.textContent = '';
        
        const name = document.getElementById('reg-name').value;
        const email = document.getElementById('reg-email').value;
        const password = document.getElementById('reg-password').value;
        const role = document.getElementById('reg-role').value;

        try {
            await apiCall('/auth/register', 'POST', { name, email, password, role });
            successMsg.textContent = 'Registration successful! Please login.';
            registerForm.reset();
            switchTab('login');
        } catch (err) {
            errorMsg.textContent = err.message;
        }
    });
});

function switchTab(tab) {
    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const tabLogin = document.getElementById('tab-login');
    const tabRegister = document.getElementById('tab-register');
    const errorMsg = document.getElementById('error-msg');
    const successMsg = document.getElementById('success-msg');

    errorMsg.textContent = '';
    // successMsg.textContent = '';

    if (tab === 'login') {
        loginForm.classList.remove('hidden');
        registerForm.classList.add('hidden');
        tabLogin.style.backgroundColor = 'var(--primary-color)';
        tabLogin.style.color = 'white';
        tabRegister.style.backgroundColor = '#E0E0E0';
        tabRegister.style.color = '#333';
    } else {
        registerForm.classList.remove('hidden');
        loginForm.classList.add('hidden');
        tabRegister.style.backgroundColor = 'var(--primary-color)';
        tabRegister.style.color = 'white';
        tabLogin.style.backgroundColor = '#E0E0E0';
        tabLogin.style.color = '#333';
    }
}

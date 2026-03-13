document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');
    
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const errorMsg = document.getElementById('errorMsg');
            const submitBtn = loginForm.querySelector('button[type="submit"]');
            
            errorMsg.style.display = 'none';
            submitBtn.textContent = 'Authenticating...';
            submitBtn.disabled = true;
            
            try {
                // Simulate network delay for effect
                await new Promise(resolve => setTimeout(resolve, 800));
                
                const data = await fetchAPI('/login', {
                    method: 'POST',
                    body: JSON.stringify({ username, password })
                });
                
                if (data.status === 'success') {
                    localStorage.setItem('rockfall_user', JSON.stringify(data.user));
                    window.location.href = 'dashboard.html';
                }
            } catch (error) {
                errorMsg.textContent = error.message || 'Invalid username or password';
                errorMsg.style.display = 'block';
                submitBtn.textContent = 'Login';
                submitBtn.disabled = false;
            }
        });
    }
});

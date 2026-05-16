document.addEventListener('DOMContentLoaded', function() {
    const loginButton = document.getElementById('loginButton');
    const signupButton = document.getElementById('signupButton');
    const logoutButton = document.getElementById('logoutButton');
    const enterButton = document.getElementById('enterButton');

    loginButton.addEventListener('click', function() {
        window.location.href = '/login';
    });

    signupButton.addEventListener('click', function() {
        window.location.href = '/register';
    });

    logoutButton.addEventListener('click', function() {
        // 模拟登出逻辑
        alert('您已登出');
        logoutButton.style.display = 'none';
        loginButton.style.display = 'inline';
        signupButton.style.display = 'inline';
    });

    enterButton.addEventListener('click', function() {
        // 检查用户是否登录
        const isLoggedIn = false; // 这里应该替换为实际的登录检查逻辑
        if (isLoggedIn) {
            window.location.href = '/dashboard';
        } else {
            alert('请先登录');
        }
    });

    // 模拟登录状态（这里应该替换为实际的登录状态检查逻辑）
    const isLoggedIn = false;
    if (isLoggedIn) {
        loginButton.style.display = 'none';
        signupButton.style.display = 'none';
        logoutButton.style.display = 'inline';
    } else {
        loginButton.style.display = 'inline';
        signupButton.style.display = 'inline';
        logoutButton.style.display = 'none';
    }
});

app.post('/send_verification_code', (req, res) => {
    const { email } = req.body;
    // 检查邮箱是否已注册的逻辑
    if (emailAlreadyRegistered(email)) {
        return res.json({ success: false, message: '邮箱已注册' });
    }
    // 发送验证码的逻辑
    const success = sendVerificationCode(email);
    if (success) {
        return res.json({ success: true });
    } else {
        return res.json({ success: false, message: '发送验证码失败' });
    }
});

app.post('/register', (req, res) => {
    const { nickname, password, email, verificationCode } = req.body;
    // 验证验证码的逻辑
    if (!verifyCode(email, verificationCode)) {
        return res.json({ success: false, message: '验证码错误' });
    }
    // 注册用户的逻辑
    const success = registerUser(nickname, password, email);
    if (success) {
        return res.json({ success: true });
    } else {
        return res.json({ success: false, message: '注册失败，请稍后再试' });
    }
});

from flask import Blueprint


from flask import (
    render_template,
    request,
    jsonify,
    redirect,
    session,
)

from flask_mail import Message
from datetime import datetime

import random
import string

from app.models import User
from app.models import VerificationCode
from .. import mail, db


ac = Blueprint("ac", __name__)


@ac.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("signup.html")

    data = request.get_json()
    nickname = data.get("nickname")
    password = data.get("password")
    email = data.get("email")
    verification_code = data.get("verificationCode")

    if not all([nickname, password, email, verification_code]):
        return jsonify(success=False, message="所有字段均为必填项")

    code_record = VerificationCode.query.filter_by(
        email=email, code=verification_code
    ).first()
    if not code_record:
        return jsonify(success=False, message="验证码错误")

    if (datetime.utcnow() - code_record.timestamp).seconds > 600:  # 10分钟过期
        db.session.delete(code_record)
        db.session.commit()
        return jsonify(success=False, message="验证码已过期")

    # 检查邮箱是否已注册
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify(success=False, message="邮箱已注册")

    user = User(
        nickname=nickname,
        password=password,
        email=email,
        join_time=datetime.now(),
        manager=0,
        can_grant_admin=0,
    )

    db.session.add(user)
    db.session.delete(code_record)
    db.session.commit()

    return jsonify(success=True, redirect_url="/login")


@ac.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not all([email, password]):
        return jsonify(success=False, message="所有字段均为必填项")

    user = User.query.filter_by(email=email, password=password).first()
    print(user)
    if user:

        session["user_info"] = user.to_dict()
        print(session["user_info"])
        return jsonify(success=True, redirect_url="/dashboard")
    else:
        return jsonify(success=False, message="邮箱或密码错误")


@ac.route("/update_psw")
def update_psw():
    return render_template("update_psw.html")


@ac.route("/send_verification_code1", methods=["POST"])
def send_verification_code1():
    data = request.get_json()
    email = data["email"]

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"success": False, "message": "邮箱未注册"})

    # 查找用户最近发送验证码的时间
    recent_code = (
        VerificationCode.query.filter_by(email=email)
        .order_by(VerificationCode.timestamp.desc())
        .first()
    )
    if (
        recent_code and (datetime.utcnow() - recent_code.timestamp).seconds < 60
    ):  # 限制为60秒
        return jsonify({"success": False, "message": "请等待60秒后再请求验证码"})

    code = "".join(random.choices(string.digits, k=6))
    timestamp = datetime.utcnow()

    if recent_code:
        recent_code.code = code
        recent_code.timestamp = timestamp
    else:
        new_code = VerificationCode(email=email, code=code, timestamp=timestamp)
        db.session.add(new_code)

    db.session.commit()

    message = Message(
        subject="您的验证码",
        recipients=[email],
        body=f"您的验证码是 {code}。验证码将在10分钟后过期。",
    )
    try:
        mail.send(message)
        return jsonify({"success": True})
    except Exception as e:
        print(e)
        return jsonify({"success": False, "message": "邮件发送失败: 邮箱不存在"})


@ac.route("/send_verification_code", methods=["POST"])
def send_verification_code():
    data = request.get_json()
    email = data["email"]

    user = User.query.filter_by(email=email).first()
    if user:
        return jsonify({"success": False, "message": "邮箱已注册"})

    # 查找用户最近发送验证码的时间
    recent_code = (
        VerificationCode.query.filter_by(email=email)
        .order_by(VerificationCode.timestamp.desc())
        .first()
    )
    if (
        recent_code and (datetime.utcnow() - recent_code.timestamp).seconds < 60
    ):  # 限制为60秒
        return jsonify({"success": False, "message": "请等待60秒后再请求验证码"})

    code = "".join(random.choices(string.digits, k=6))
    timestamp = datetime.utcnow()

    if recent_code:
        recent_code.code = code
        recent_code.timestamp = timestamp
    else:
        new_code = VerificationCode(email=email, code=code, timestamp=timestamp)
        db.session.add(new_code)

    db.session.commit()

    message = Message(
        subject="您的验证码",
        recipients=[email],
        body=f"您的验证码是 {code}。验证码将在10分钟后过期。",
    )
    try:
        mail.send(message)
        return jsonify({"success": True})
    except Exception as e:
        print(e)
        return jsonify({"success": False, "message": "邮件发送失败: 邮箱不存在"})


@ac.route("/reset_password", methods=["POST"])
def reset_password():
    data = request.get_json()
    email = data["email"]
    verification_code = data["verificationCode"]
    new_password = data["newPassword"]

    code_record = VerificationCode.query.filter_by(
        email=email, code=verification_code
    ).first()
    if not code_record:
        return jsonify({"success": False, "message": "验证码错误"})

    if (datetime.utcnow() - code_record.timestamp).seconds > 600:  # 10分钟过期
        db.session.delete(code_record)
        db.session.commit()
        return jsonify({"success": False, "message": "验证码已过期"})

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"success": False, "message": "用户不存在"})

    user.password = new_password  # 这里应当加密密码
    db.session.commit()
    db.session.delete(code_record)
    db.session.commit()

    return jsonify({"success": True})


@ac.route("/update_password", methods=["POST"])
def update_password():
    data = request.get_json()
    current_password = data.get("currentPassword")
    new_password = data.get("newPassword")

    if not all([current_password, new_password]):
        return jsonify({"success": False, "message": "请求数据不完整"}), 400

    user_id = session.get("user_info", {}).get("id")
    if not user_id:
        return jsonify({"success": False, "message": "用户未登录"}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"success": False, "message": "用户不存在"}), 404

    if user.password != current_password:
        return jsonify({"success": False, "message": "当前密码错误"}), 400

    if len(new_password) < 8:
        return jsonify({"success": False, "message": "密码长度不能少于8个字符"}), 400

    user.password = new_password
    db.session.commit()

    return jsonify({"success": True, "message": "密码更新成功"})


@ac.route("/logout")
def logout():
    session.pop("user_info", None)

    return redirect("/login")


@ac.route("/is_logged_in", methods=["GET"])
def is_logged_in():
    user_info = session.get("user_info")
    if user_info:
        return jsonify(is_logged_in=True)
    else:
        return jsonify(is_logged_in=False)

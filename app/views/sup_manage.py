from flask import Blueprint


from flask import (
    request,
    jsonify,
    session,
)

from datetime import datetime
import subprocess
import os
from app import db
from app.models import User

sup = Blueprint("sup", __name__)


def check_permission():
    user_id = session.get("user_info", {}).get("id")
    if user_id is None:
        return False
    user = User.query.filter_by(id=user_id).first()
    return user is not None and user.can_grant_admin == 1


@sup.route("/api/check_admin_permission", methods=["GET"])
def check_admin_permission():
    user_id = session["user_info"]["id"]
    user = User.query.filter_by(id=user_id).first()
    if user and user.can_grant_admin:
        return jsonify({"can_grant_admin": True})
    else:
        return jsonify({"can_grant_admin": False})


@sup.route("/backup", methods=["POST"])
def backup_database():
    if not check_permission():
        return jsonify({"status": "error", "message": "Permission denied"}), 403

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    backup_file = f"backup_{timestamp}.sql"
    db_user = os.getenv("DB_USER", "root")
    db_pass = os.getenv("DB_PASSWORD", "")
    db_name = os.getenv("DB_NAME", "bibianshu")
    try:
        with open(backup_file, "wb") as f:
            subprocess.run(
                ["mysqldump", "-u", db_user, f"-p{db_pass}", db_name],
                stdout=f,
                stderr=subprocess.PIPE,
                check=True,
            )
        return (
            jsonify({"status": "success", "message": f"Backup saved to {backup_file}"}),
            200,
        )
    except subprocess.CalledProcessError as e:
        error_message = e.stderr.decode() if e.stderr else "Backup failed"
        return jsonify({"status": "error", "message": error_message}), 500


@sup.route("/restore", methods=["POST"])
def restore_database():
    if not check_permission():
        return jsonify({"status": "error", "message": "Permission denied"}), 403

    backup_file = request.form.get("backup_file")
    if not backup_file:
        return jsonify({"status": "error", "message": "No backup file specified"}), 400

    db_user = os.getenv("DB_USER", "root")
    db_pass = os.getenv("DB_PASSWORD", "")
    db_name = os.getenv("DB_NAME", "bibianshu")
    try:
        subprocess.run(
            ["mysql", "-u", db_user, f"-p{db_pass}", db_name, "<", backup_file],
            shell=True,
            check=True,
        )
        return (
            jsonify(
                {
                    "status": "success",
                    "message": f"Database restored from {backup_file}",
                }
            ),
            200,
        )
    except subprocess.CalledProcessError:
        return jsonify({"status": "error", "message": "Restore failed"}), 500


@sup.route("/api/grant_admin", methods=["POST"])
def grant_admin():
    # 获取请求体中的数据
    data = request.get_json()

    player_id = data.get("player_id")

    user_id = session.get("user_info", {}).get("id")
    user = User.query.filter_by(id=user_id).first()

    if not user or not user.can_grant_admin:
        return jsonify({"success": False, "message": "您没有权限执行此操作"})

    player = User.query.filter_by(id=player_id).first()
    if player:
        player.manager = 1
        db.session.commit()
        return jsonify({"success": True, "message": "授权成功"})
    else:
        return jsonify({"success": False, "message": "玩家未找到"})


@sup.route("/api/revoke_admin", methods=["POST"])
def revoke_admin():
    # 获取请求体中的数据
    data = request.get_json()
    player_id = data.get("player_id")

    # 获取当前用户 ID 和权限信息
    user_id = session.get("user_info", {}).get("id")
    user = User.query.filter_by(id=user_id).first()

    if not user or not user.can_grant_admin:
        return jsonify({"success": False, "message": "您没有权限执行此操作"})

    # 查找要取消授权的玩家
    player = User.query.filter_by(id=player_id).first()
    if player:
        player.manager = 0
        db.session.commit()  # 确保你的 User 模型有 save() 方法或使用适当的提交方法
        return jsonify({"success": True, "message": "取消授权成功"})
    else:
        return jsonify({"success": False, "message": "玩家未找到"})

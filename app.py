import re
import traceback

from flask import (
    Flask,
    render_template,
    flash,
    request,
    jsonify,
    redirect,
    session,
    url_for,
)
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_mail import Mail, Message
from datetime import datetime
import subprocess
import random
import string
from flask_cors import CORS
import os

from sqlalchemy.exc import SQLAlchemyError
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", "change-me-in-production")
CORS(app)
# 配置MySQL数据库
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "mysql+pymysql://root:root@localhost:3306/bibianshu"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_size": 10, "max_overflow": 20}
# 配置邮件服务
app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.qq.com")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", "465"))
app.config["MAIL_USE_SSL"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME", "")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD", "")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER", os.getenv("MAIL_USERNAME", ""))

mail = Mail(app)

# 配置上传文件夹和允许的文件类型
champion_UPLOAD_FOLDER = "static/img/champions"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
app.config["champion_UPLOAD_FOLDER"] = champion_UPLOAD_FOLDER
app.config["SKIN_UPLOAD_FOLDER"] = "static/img/skins/"
app.config["equipment_UPLOAD_FOLDER"] = "static/img/equipments/"
app.config["avatars_UPLOAD_FOLDER"] = "static/img/avatars"


def backup_database():
    db_url = os.getenv("DATABASE_URL", "")
    subprocess.run(["mysqldump", db_url])


def restore_database(backup_file):
    db_url = os.getenv("DATABASE_URL", "")
    subprocess.run(["mysql", db_url, "<", backup_file])


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_user_data(user_id):
    # 使用 SQLAlchemy 查询用户数据
    user = Users.query.filter_by(id=user_id).first()
    users = User.query.filter_by(id=user_id).first()
    avatar = Avatars.query.filter_by(id=user.avatar_id).first()
    print(user)
    # 将用户数据返回为字典格式
    if user:

        return {
            "nickname": user.nickname,
            "nickname_code": user.nickname_code,
            "level": user.level,
            "status": user.status,
            "points": user.points,
            "orange_essence": user.orange_essence,
            "blue_essence": user.blue_essence,
            "champion_count": user.champion_count,
            "skin_count": user.skin_count,
            "ward_count": user.ward_count,
            "total_games": user.total_games,
            "total_win_rate": float(user.total_win_rate),
            "mvp_svp_count": user.mvp_svp_count,
            "win_games": user.win_games,
            "manager": users.manager,
            "avatar_name": avatar.name,
        }
    return None


def get_game_data():

    game = Game.query.filter_by(id=1).first()
    if game:
        return {
            "id": game.id,
            "hero_count": game.hero_count,
            "skin_count": game.skin_count,
            "player_count": game.player_count,
            "equipment_count": game.equipment_count,
            "summoner_skill_count": game.summoner_skill_count,
            "game_name": game.game_name,
        }


class Runes(db.Model):
    __tablename__ = "runes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String, nullable=False)
    description = db.Column(db.String, nullable=True)
    class_type = db.Column(
        db.Enum("精密", "巫术", "主宰", "启迪", "坚决"), nullable=False
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "class_type": self.class_type,
        }


class Avatars(db.Model):
    __tablename__ = "avatars"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)

    def __repr__(self):
        return f"<Avatar(id={self.id}, name={self.name})>"


class SummonerSkills(db.Model):
    __tablename__ = "summonerskills"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200), nullable=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "description": self.description}


class VerificationCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    code = db.Column(db.String(6), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<VerificationCode {self.email}>"


class User(db.Model):
    def to_dict(self):
        return {"id": self.id, "email": self.email, "password": self.password}

    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(8), nullable=False)
    password = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    manager = db.Column(db.Integer)
    join_time = db.Column(db.DateTime, nullable=False, default=datetime.now())
    can_grant_admin = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<User {self.email}>"


class Game(db.Model):
    __tablename__ = "game"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    hero_count = db.Column(db.Integer, nullable=False)
    skin_count = db.Column(db.Integer, nullable=False)
    player_count = db.Column(db.Integer, nullable=False)
    equipment_count = db.Column(db.Integer, nullable=False)
    summoner_skill_count = db.Column(db.Integer, nullable=False)
    game_name = db.Column(db.String(50), nullable=False)


class Equipment(db.Model):
    __tablename__ = "equipments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(500))
    health = db.Column(db.Integer)
    attack_damage = db.Column(db.Integer)
    ability_power = db.Column(db.Integer)
    armor = db.Column(db.Integer)
    magic_resistance = db.Column(db.Integer)
    attack_speed = db.Column(db.Float)
    critical_chance = db.Column(db.Float)
    cooldown_reduction = db.Column(db.Float)
    lifesteal = db.Column(db.Float)
    armor_penetration = db.Column(db.Float)
    magic_penetration = db.Column(db.Float)
    movement_speed = db.Column(db.Float)
    tenacity = db.Column(db.Float)
    flat_armor_penetration = db.Column(db.Integer)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "description": self.description,
            "health": self.health,
            "attack_damage": self.attack_damage,
            "ability_power": self.ability_power,
            "armor": self.armor,
            "magic_resistance": self.magic_resistance,
            "attack_speed": self.attack_speed,
            "critical_chance": self.critical_chance,
            "cooldown_reduction": self.cooldown_reduction,
            "lifesteal": self.lifesteal,
            "armor_penetration": self.armor_penetration,
            "magic_penetration": self.magic_penetration,
            "movement_speed": self.movement_speed,
            "tenacity": self.tenacity,
            "flat_armor_penetration": self.flat_armor_penetration,
        }


class Users(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(16), nullable=False)  # 对应 VARCHAR(16)
    nickname_code = db.Column(db.String(16))  # 对应 nickname_code VARCHAR(16)
    level = db.Column(db.Integer)
    status = db.Column(db.String(20))  # 对应 status VARCHAR(20)
    points = db.Column(db.Integer)
    orange_essence = db.Column(db.Integer)
    blue_essence = db.Column(db.Integer)
    champion_count = db.Column(db.Integer)  # 对应 champion_count INT
    skin_count = db.Column(db.Integer)  # 对应 skin_count INT
    ward_count = db.Column(db.Integer)  # 对应 ward_count INT
    total_games = db.Column(db.Integer)
    total_win_rate = db.Column(db.Numeric(5, 2))  # 对应 DECIMAL(5,2)
    mvp_svp_count = db.Column(db.Integer)  # 对应 mvp_svp_count INT
    win_games = db.Column(db.Integer)
    avatar_id = db.Column(db.Integer, db.ForeignKey("avatars.id"), default=1)


class Userchampions(db.Model):
    __tablename__ = "userchampions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    champion_id = db.Column(db.Integer)
    acquisition_date = db.Column(db.DateTime, nullable=False, default=datetime.now())


class Userskins(db.Model):
    __tablename__ = "userskins"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    skin_id = db.Column(db.Integer, db.ForeignKey("skins.id"), nullable=False)
    acquisition_date = db.Column(db.DateTime, nullable=False, default=datetime.now())
    user = db.relationship("User", backref=db.backref("owned_skins", lazy=True))
    skin = db.relationship("Skins", backref=db.backref("owned_by_users", lazy=True))


class Champions(db.Model):
    __tablename__ = "champions"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(16), nullable=False)
    name = db.Column(db.String(16), nullable=False)
    region = db.Column(db.String(16), nullable=False)
    price_points = db.Column(db.Integer)
    price_blue_essence = db.Column(db.Integer)
    passive_skill_code = db.Column(db.Integer)
    q_skill_code = db.Column(db.Integer)
    w_skill_code = db.Column(db.Integer)
    e_skill_code = db.Column(db.Integer)
    r_skill_code = db.Column(db.Integer)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "name": self.name,
            "region": self.region,
            "price_points": self.price_points,
            "price_blue_essence": self.price_blue_essence,
            "passive_skill_code": self.passive_skill_code,
            "q_skill_code": self.q_skill_code,
            "w_skill_code": self.w_skill_code,
            "e_skill_code": self.e_skill_code,
            "r_skill_code": self.r_skill_code,
        }


class Skins(db.Model):
    __tablename__ = "skins"
    id = db.Column(db.Integer, primary_key=True)
    skin_name = db.Column(db.String(16), nullable=False)
    champion_id = db.Column(db.Integer, db.ForeignKey("champions.id"))
    price = db.Column(db.Integer)
    available = db.Column(
        db.Boolean, default=True
    )  # True if available, False otherwise

    champion = db.relationship("Champions", backref=db.backref("skins", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "skin_name": self.skin_name,
            "price": self.price,
            "available": self.available,
        }


class PlayerTransaction(db.Model):
    __tablename__ = "playertransactions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    player_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    item_type = db.Column(db.Enum("hero", "skin"), nullable=False)
    item_id = db.Column(db.Integer, nullable=False)
    currency = db.Column(
        db.Enum("blue_essence", "orange_essence", "points"), nullable=False
    )
    amount = db.Column(db.Integer, nullable=False)
    transaction_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", backref=db.backref("transactions", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "user_name": self.user_name,
            "item_type": self.item_type,
            "item_name": self.item_name,
            "currency": self.currency,
            "amount": self.amount,
            "transaction_time": self.transaction_time.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),  # Format if needed
        }

    def __repr__(self):
        return f"<PlayerTransaction {self.id} player_id={self.player_id} item_type={self.item_type} item_id={self.item_id} currency={self.currency} amount={self.amount}>"


class GameStats(db.Model):

    __tablename__ = "gamestats"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    player_id = db.Column(db.Integer, nullable=False)
    player_nickname = db.Column(db.String(255), nullable=False)
    hero_id = db.Column(db.Integer, nullable=False)
    skin_id = db.Column(db.Integer, nullable=False)
    level = db.Column(db.Integer, nullable=False)
    summoner_skill1_id = db.Column(db.Integer, nullable=False)
    summoner_skill2_id = db.Column(db.Integer, nullable=False)
    equipment1_id = db.Column(db.Integer, nullable=True)
    equipment2_id = db.Column(db.Integer, nullable=True)
    equipment3_id = db.Column(db.Integer, nullable=True)
    equipment4_id = db.Column(db.Integer, nullable=True)
    equipment5_id = db.Column(db.Integer, nullable=True)
    equipment6_id = db.Column(db.Integer, nullable=True)
    kills = db.Column(db.Integer, nullable=False)
    deaths = db.Column(db.Integer, nullable=False)
    assists = db.Column(db.Integer, nullable=False)
    cs = db.Column(db.Integer, nullable=False)
    gold = db.Column(db.Integer, nullable=False)
    game_duration = db.Column(db.String(50), nullable=False)  # 时间格式如： 00:30:45
    result = db.Column(db.Enum("win", "loss"), nullable=False)
    mvp_or_svp = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.now())

    def __repr__(self):
        return f"<GameStats {self.id} - {self.hero_name} - {self.result}>"


def check_permission():
    user_id = session.get("user_info", {}).get("id")
    if user_id is None:
        return False
    user = User.query.filter_by(id=user_id).first()
    return user is not None and user.can_grant_admin == 1


@app.route("/backup", methods=["POST"])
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


@app.route("/restore", methods=["POST"])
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


@app.route("/")
def index():
    user_info = session.get("user_info")
    if user_info:
        return render_template("index.html", is_logged_in=True)
    else:
        return render_template("index.html", is_logged_in=False)


@app.route("/register", methods=["GET", "POST"])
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


@app.route("/login", methods=["GET", "POST"])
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


@app.route("/update_psw")
def update_psw():
    return render_template("update_psw.html")


@app.route("/dashboard")
def dashboard():
    if "user_info" in session:
        user_id = session["user_info"]["id"]
        user_data = get_user_data(user_id)
        game_data = get_game_data()
        if user_data:
            return render_template("dashboard.html", user=user_data, game=game_data)
        else:
            flash("User not found")
            return redirect("/login")
    else:
        flash("User not found")
        return redirect("/login")


@app.route("/gamestats_display")
def gamestats_display():
    if "user_info" not in session:
        return redirect("/login")
    return render_template("gamestats_display.html")


@app.route("/single_user_gamestats")
def single_user_gamestats():
    if "user_info" not in session:
        return redirect("/login")
    return render_template("single_user_gamestats.html")


@app.route("/manage_avatar")
def manage_avatar():
    if "user_info" not in session:
        return redirect("/login")
    return render_template("manage_avatar.html")


@app.route("/shop")
def shop():
    if "user_info" not in session:
        return redirect("/login")

    user_id = session["user_info"]["id"]
    user = Users.query.filter_by(id=user_id).first()
    blue_essence = user.blue_essence
    points = user.points

    # 确认是否正确获取了用户的数据
    print(
        f"Blue Essence: {blue_essence}, Points: {points}, Type of BE: {type(blue_essence)}"
    )

    return render_template(
        "shop.html",
        blueEssenceBalance=blue_essence,
        pointsBalance=points,
    )


@app.route("/collection")
def collection():
    if "user_info" not in session:
        return redirect("/login")
    user_id = session["user_info"]["id"]
    user = Users.query.get(user_id)
    if user is None:
        return redirect("/login")
    avatar = Avatars.query.filter_by(id=user.avatar_id).first()
    avatar_name = avatar.name

    return render_template(
        "collection.html",
        nickname=user.nickname,
        nickname_code=user.nickname_code,
        avatar_name=avatar_name,
    )


@app.route("/manage-champions")
def manage_champions():
    # 检查用户是否登录
    if "user_info" not in session:
        print("未登录")
        flash("请先登录.", "danger")
        return redirect(url_for("login"))

    user_id = session["user_info"]["id"]
    # 从数据库中获取用户信息
    user = db.session.query(User).filter_by(id=user_id).first()

    # 检查用户是否是管理员
    if user.manager == 1:
        return render_template("manage_champions.html")
    else:
        flash("暂无权访问，请联系管理员.", "danger")
        return redirect(url_for("dashboard"))  # 重定向到用户的dashboard或其他合适的页面


@app.route("/add-hero-form", methods=["GET"])
def add_hero_form():
    return render_template("manage_champions.html")


@app.route("/player_trade_record")
def player_trade_record():
    if "user_info" not in session:
        return redirect("/login")

    user_id = session["user_info"]["id"]
    transactions = PlayerTransaction.query.filter_by(player_id=user_id).all()
    user = Users.query.filter_by(id=user_id).first()
    champions = Champions.query.all()
    skins = Skins.query.all()
    champion_names = {
        champion.id: f"{champion.title} {champion.name}" for champion in champions
    }
    skin_names = {skin.id: skin.skin_name for skin in skins}
    users = {u.id: u.nickname + "#" + u.nickname_code for u in Users.query.all()}
    for transaction in transactions:
        if transaction.item_type == "hero":
            transaction.item_name = champion_names.get(
                transaction.item_id, "Unknown Hero"
            )
        elif transaction.item_type == "skin":
            transaction.item_name = skin_names.get(transaction.item_id, "Unknown Skin")
        else:
            transaction.item_name = "Unknown Item"
        transaction.user_name = users.get(transaction.player_id, "Unknown User")
    transactions = transactions[::-1]
    return render_template(
        "player_trade_record.html", transactions=transactions, user=user
    )


@app.route("/players_trade_record")
def players_trade_record():
    if "user_info" not in session:
        return redirect("/login")

    user_id = session["user_info"]["id"]
    user = User.query.filter_by(id=user_id, manager=1).first()

    if user:
        transactions = PlayerTransaction.query.all()
        champions = Champions.query.all()
        skins = Skins.query.all()

        champion_names = {
            champion.id: f"{champion.title} {champion.name}" for champion in champions
        }
        skin_names = {skin.id: skin.skin_name for skin in skins}
        users = {u.id: u.nickname + "#" + u.nickname_code for u in Users.query.all()}

        for transaction in transactions:
            if transaction.item_type == "hero":
                transaction.item_name = champion_names.get(
                    transaction.item_id, "Unknown Hero"
                )
            elif transaction.item_type == "skin":
                transaction.item_name = skin_names.get(
                    transaction.item_id, "Unknown Skin"
                )
            else:
                transaction.item_name = "Unknown Item"

            transaction.user_name = users.get(transaction.player_id, "Unknown User")

        # Convert transactions to dictionaries
        transactions_list = [
            transaction.to_dict() for transaction in transactions[::-1]
        ]

        return render_template(
            "players_trade_record.html", transactions=transactions_list
        )
    else:
        return redirect("/login")


@app.route("/manage-equipments")
def manage_equipments():
    # 检查用户是否登录
    if "user_info" not in session:
        print("未登录")
        flash("请先登录.", "danger")
        return redirect(url_for("login"))

    user_id = session["user_info"]["id"]
    # 从数据库中获取用户信息
    user = db.session.query(User).filter_by(id=user_id).first()

    # 检查用户是否是管理员
    if user.manager == 1:
        return render_template("manage_equipment.html")
    else:
        flash("暂无权访问，请联系管理员.", "danger")
        return redirect(url_for("dashboard"))  # 重定向到用户的dashboard或其他合适的页面


@app.route("/manage_game")
def manage_game():
    # 检查用户是否登录
    if "user_info" not in session:
        flash("请先登录.", "danger")
        return redirect(url_for("login"))

    user_id = session["user_info"]["id"]
    # 从数据库中获取用户信息
    user = db.session.query(User).filter_by(id=user_id).first()

    # 检查用户是否是管理员
    if user.manager == 1 or user.can_grant_admin:
        return render_template("manage_game.html")
    else:
        flash("暂无权访问，请联系管理员.", "danger")
        return redirect(url_for("dashboard"))


@app.route("/manage-skins")
def manage_skins():
    # 检查用户是否登录
    if "user_info" not in session:
        print("未登录")
        flash("请先登录.", "danger")
        return redirect(url_for("login"))

    user_id = session["user_info"]["id"]
    # 从数据库中获取用户信息
    user = db.session.query(User).filter_by(id=user_id).first()

    # 检查用户是否是管理员
    if user.manager == 1:
        return render_template("manage_skins.html")
    else:
        flash("暂无权访问，请联系管理员.", "danger")
        return redirect(url_for("dashboard"))  # 重定向到用户的dashboard或其他合适的页面


@app.route("/input_game")
def input_game():
    if "user_info" not in session:
        return redirect("/login")
    user_id = session["user_info"]["id"]
    return render_template("input_game.html", user_id=user_id)


@app.route("/recharge", methods=["POST"])
def recharge():
    if "user_info" not in session:
        return jsonify({"success": False, "message": "用户未登录"}), 401

    user_id = session["user_info"]["id"]
    amount = request.json.get("amount", 0)

    if not amount or amount <= 0:
        return jsonify({"success": False, "message": "无效的充值金额"}), 400

    user = Users.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({"success": False, "message": "用户不存在"}), 404

    points_to_add = amount * 100
    user.points += points_to_add

    try:
        db.session.commit()
        return jsonify({"success": True, "message": "充值成功"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": "充值失败", "error": str(e)}), 500


@app.route("/api/rune-pages", methods=["GET"])
def get_rune_pages():
    # 从数据库中获取所有符文
    runes = Runes.query.all()

    rune_pages = {}
    for rune in runes:
        if rune.class_type not in rune_pages:
            rune_pages[rune.class_type] = {"name": rune.class_type, "runes": []}
        rune_pages[rune.class_type]["runes"].append(
            {
                "name": rune.name,
                "description": rune.description,
            }
        )
    print(list(rune_pages.values()))
    return jsonify(list(rune_pages.values()))


@app.route("/api/gamestats", methods=["GET"])
def get_game_stats():
    # 获取所有战绩数据
    game_stats = GameStats.query.all()

    # 存储所有战绩数据的列表
    result = []

    for stat in game_stats:
        # 从数据库中获取相关的标题和名称
        hero = Champions.query.filter_by(id=stat.hero_id).first()
        skin = Skins.query.filter_by(id=stat.skin_id).first() if stat.skin_id else None
        summoner_skill1 = SummonerSkills.query.filter_by(
            id=stat.summoner_skill1_id
        ).first()
        summoner_skill2 = SummonerSkills.query.filter_by(
            id=stat.summoner_skill2_id
        ).first()
        equipment1 = (
            Equipment.query.filter_by(id=stat.equipment1_id).first()
            if stat.equipment1_id
            else None
        )
        equipment2 = (
            Equipment.query.filter_by(id=stat.equipment2_id).first()
            if stat.equipment2_id
            else None
        )
        equipment3 = (
            Equipment.query.filter_by(id=stat.equipment3_id).first()
            if stat.equipment3_id
            else None
        )
        equipment4 = (
            Equipment.query.filter_by(id=stat.equipment4_id).first()
            if stat.equipment4_id
            else None
        )
        equipment5 = (
            Equipment.query.filter_by(id=stat.equipment5_id).first()
            if stat.equipment5_id
            else None
        )
        equipment6 = (
            Equipment.query.filter_by(id=stat.equipment6_id).first()
            if stat.equipment6_id
            else None
        )

        # 构建战绩数据的字典
        stat_dict = {
            "id": stat.id,
            "player_nickname": stat.player_nickname,
            "hero_name": hero.title if hero else "Unknown",
            "skin_name": skin.skin_name if skin else "无",
            "level": stat.level,
            "summoner_skill1_name": (
                summoner_skill1.name if summoner_skill1 else "Unknown"
            ),
            "summoner_skill2_name": (
                summoner_skill2.name if summoner_skill2 else "Unknown"
            ),
            "equipment1_name": equipment1.name if equipment1 else "空·",
            "equipment2_name": equipment2.name if equipment2 else "空",
            "equipment3_name": equipment3.name if equipment3 else "空",
            "equipment4_name": equipment4.name if equipment4 else "空",
            "equipment5_name": equipment5.name if equipment5 else "空",
            "equipment6_name": equipment6.name if equipment6 else "空",
            "kills": stat.kills,
            "deaths": stat.deaths,
            "assists": stat.assists,
            "cs": stat.cs,
            "gold": stat.gold,
            "game_duration": str(stat.game_duration),
            "result": "胜利" if stat.result == "win" else "失败",
            "mvp_or_svp": "是" if stat.mvp_or_svp else "No",
            "timestamp": (
                stat.timestamp.strftime("%Y-%m-%dT%H:%M:%S")
                if stat.timestamp
                else "Unknown"
            ),
        }

        # 将战绩字典添加到结果列表
        result.append(stat_dict)

    return jsonify(result)


@app.route("/api/single_user_gamestats", methods=["GET"])
def get_single_user_game_stats():
    player_id = session["user_info"]["id"]

    if player_id is None:
        return jsonify({"error": "Missing player_id parameter"}), 400

    game_stats = GameStats.query.filter_by(player_id=player_id).all()

    if not game_stats:
        return jsonify({"message": "No game stats found for this user"}), 404

    result = []

    for stat in game_stats:
        # 从数据库中获取相关的标题和名称
        hero = Champions.query.filter_by(id=stat.hero_id).first()
        skin = Skins.query.filter_by(id=stat.skin_id).first() if stat.skin_id else None
        summoner_skill1 = SummonerSkills.query.filter_by(
            id=stat.summoner_skill1_id
        ).first()
        summoner_skill2 = SummonerSkills.query.filter_by(
            id=stat.summoner_skill2_id
        ).first()
        equipment1 = (
            Equipment.query.filter_by(id=stat.equipment1_id).first()
            if stat.equipment1_id
            else None
        )
        equipment2 = (
            Equipment.query.filter_by(id=stat.equipment2_id).first()
            if stat.equipment2_id
            else None
        )
        equipment3 = (
            Equipment.query.filter_by(id=stat.equipment3_id).first()
            if stat.equipment3_id
            else None
        )
        equipment4 = (
            Equipment.query.filter_by(id=stat.equipment4_id).first()
            if stat.equipment4_id
            else None
        )
        equipment5 = (
            Equipment.query.filter_by(id=stat.equipment5_id).first()
            if stat.equipment5_id
            else None
        )
        equipment6 = (
            Equipment.query.filter_by(id=stat.equipment6_id).first()
            if stat.equipment6_id
            else None
        )

        stat_dict = {
            "id": stat.id,
            "player_nickname": stat.player_nickname,
            "hero_name": hero.title if hero else "Unknown",
            "skin_name": skin.skin_name if skin else "无",
            "level": stat.level,
            "summoner_skill1_name": (
                summoner_skill1.name if summoner_skill1 else "Unknown"
            ),
            "summoner_skill2_name": (
                summoner_skill2.name if summoner_skill2 else "Unknown"
            ),
            "equipment1_name": equipment1.name if equipment1 else "空",
            "equipment2_name": equipment2.name if equipment2 else "空",
            "equipment3_name": equipment3.name if equipment3 else "空",
            "equipment4_name": equipment4.name if equipment4 else "空",
            "equipment5_name": equipment5.name if equipment5 else "空",
            "equipment6_name": equipment6.name if equipment6 else "空",
            "kills": stat.kills,
            "deaths": stat.deaths,
            "assists": stat.assists,
            "cs": stat.cs,
            "gold": stat.gold,
            "game_duration": str(stat.game_duration),
            "result": "胜利" if stat.result == "win" else "失败",
            "mvp_or_svp": "是" if stat.mvp_or_svp else "否",
            "timestamp": (
                stat.timestamp.strftime("%Y-%m-%dT%H:%M:%S")
                if stat.timestamp
                else "Unknown"
            ),
        }

        result.append(stat_dict)

    return jsonify(result)


@app.route("/add-avatar", methods=["POST"])
def add_avatar():
    if "image" not in request.files:
        return jsonify({"success": False, "message": "没有上传文件"}), 400

    file = request.files["image"]
    name = request.form.get("name")

    if file.filename == "":
        return jsonify({"success": False, "message": "没有选择文件"}), 400

    if not name:
        return jsonify({"success": False, "message": "没有提供头像名字"}), 400

    if not allowed_file(file.filename):
        return (
            jsonify(
                {
                    "success": False,
                    "message": "文件格式不支持，仅支持 PNG、JPG、JPEG 和 WEBP 格式",
                }
            ),
            400,
        )

    try:
        # 使用上传文件的原始名称作为文件名
        original_filename = secure_filename(file.filename)
        file_extension = os.path.splitext(original_filename)[1]
        saved_filename = f"{name}{file_extension}"
        file_path = os.path.join(app.config["avatars_UPLOAD_FOLDER"], saved_filename)

        # 保存文件
        file.save(file_path)

        # 检查头像名字是否已存在
        existing_avatar = Avatars.query.filter_by(name=name).first()
        if existing_avatar:
            os.remove(file_path)  # 删除已保存的文件
            return (
                jsonify(
                    {"success": False, "message": "头像名字已存在，请选择其他名字"}
                ),
                400,
            )

        # 添加新头像记录
        new_avatar = Avatars(name=name)
        db.session.add(new_avatar)
        db.session.commit()

        return jsonify({"success": True, "message": "头像添加成功"}), 200

    except Exception as e:
        # 处理异常并返回错误信息
        return jsonify({"success": False, "message": f"出现错误: {str(e)}"}), 500


@app.route("/api/avatars", methods=["GET"])
def get_avatars():
    try:
        avatars = Avatars.query.all()
        avatar_list = [{"id": avatar.id, "name": avatar.name} for avatar in avatars]
        print(avatar_list)
        return jsonify(avatar_list)
    except SQLAlchemyError as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/update_avatar", methods=["POST"])
def update_avatar():
    data = request.json
    avatar_id = data.get("avatar_id")
    user_id = session["user_info"]["id"]

    if not avatar_id or not user_id:
        return jsonify({"success": False, "message": "缺少必要参数"}), 400

    try:
        user = Users.query.get(user_id)
        if not user:
            return jsonify({"success": False, "message": "用户不存在"}), 404

        user.avatar_id = avatar_id
        db.session.commit()
        # 返回成功的响应
        return jsonify({"success": True, "message": "头像更新成功"})

    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/champion_skins", methods=["GET"])
def get_skins_by_hero():
    hero_title = request.args.get("hero")
    user_id = request.args.get("user_id")  # 假设前端传递了用户ID

    if not hero_title or not user_id:
        return jsonify({"error": "Missing hero name or user ID"}), 400

    champion = Champions.query.filter_by(title=hero_title).first()
    if not champion:
        return jsonify({"error": "Hero not found"}), 404

    # 获取所有用户拥有的皮肤ID
    user_skin_ids = db.session.query(Userskins.skin_id).filter_by(user_id=user_id).all()
    user_skin_ids = {skin_id for (skin_id,) in user_skin_ids}

    skins = Skins.query.filter_by(champion_id=champion.id).all()

    skin_list = []
    for skin in skins:
        if skin.id in user_skin_ids:
            skin_list.append({"id": skin.id, "skin_name": skin.skin_name})

    return jsonify(skin_list)


@app.route("/api/runes", methods=["GET"])
def get_runes():
    try:
        runes = Runes.query.all()
        runes_list = [rune.to_dict() for rune in runes]
        return jsonify({"runes": runes_list})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/summoner-skills", methods=["GET"])
def get_summoner_skills():
    skills = SummonerSkills.query.all()
    skill_list = [{"id": skill.id, "name": skill.name} for skill in skills]

    return jsonify({"skills": skill_list})


@app.route("/api/equipment", methods=["GET"])
def get_equipment():
    equipment = Equipment.query.all()
    equipment_list = [{"id": eq.id, "name": eq.name} for eq in equipment]
    return jsonify({"equipment": equipment_list})


@app.route("/api/add-game-stats", methods=["POST"])
def add_game_stats():
    try:
        data = request.json

        required_fields = [
            "hero_name",
            "skin_name",
            "level",
            "summoner_skill1_id",
            "summoner_skill2_id",
            "equipment1_id",
            "equipment2_id",
            "equipment3_id",
            "equipment4_id",
            "equipment5_id",
            "equipment6_id",
            "kills",
            "deaths",
            "assists",
            "cs",
            "gold",
            "game_duration",
            "result",
            "mvp_or_svp",
        ]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"缺少必填字段: {field}"}), 400
        hero = Champions.query.filter_by(title=data["hero_name"]).first()

        if not hero:
            return jsonify({"error": "未找到指定的英雄"}), 400
        skin = Skins.query.filter_by(
            skin_name=data["skin_name"], champion_id=hero.id
        ).first()
        if not skin and data["skin_name"]:
            return jsonify({"error": "未找到指定的皮肤"}), 400

        rune = Runes.query.filter_by(id=data.get("rune")).first()
        if not rune:
            return jsonify({"error": "未找到指定的符文"}), 400
        equipment_ids = [
            data.get(f"equipment{i}_id")
            for i in range(1, 7)
            if data.get(f"equipment{i}_id") is not None
        ]
        equipments = Equipment.query.filter(Equipment.id.in_(equipment_ids)).all()
        if len(equipments) != len(set(equipment_ids)):
            return jsonify({"error": "某些装备未找到"}), 400

        mvp_or_svp = data.get("mvp_or_svp") == "true"
        champion_info = Champions.query.filter_by(title=data["hero_name"]).first()
        skin_info = Skins.query.filter_by(skin_name=data["skin_name"]).first()

        if skin_info is None:
            skin_ans = None
        else:
            skin_ans = skin_info.id
        user_id = session["user_info"]["id"]
        user_info = Users.query.filter_by(id=user_id).first()
        user_info.blue_essence += 100
        user_info.orange_essence += 100
        user_info.level += 1
        game_stats = GameStats(
            player_id=user_id,
            player_nickname=user_info.nickname + "#" + user_info.nickname_code,
            hero_id=champion_info.id,
            skin_id=skin_ans,
            level=data["level"],
            summoner_skill1_id=data["summoner_skill1_id"],
            summoner_skill2_id=data["summoner_skill2_id"],
            equipment1_id=data["equipment1_id"],
            equipment2_id=data["equipment2_id"],
            equipment3_id=data["equipment3_id"],
            equipment4_id=data["equipment4_id"],
            equipment5_id=data["equipment5_id"],
            equipment6_id=data["equipment6_id"],
            kills=data["kills"],
            deaths=data["deaths"],
            assists=data["assists"],
            cs=data["cs"],
            gold=data["gold"],
            game_duration=data["game_duration"],
            result=data["result"],
            mvp_or_svp=mvp_or_svp,
            timestamp=datetime.now(),
        )
        db.session.add(game_stats)
        db.session.commit()

        return jsonify({"success": True, "message": "战绩已成功添加"}), 201

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500


@app.route("/send_verification_code1", methods=["POST"])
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


@app.route("/send_verification_code", methods=["POST"])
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


@app.route("/reset_password", methods=["POST"])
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


@app.route("/update_password", methods=["POST"])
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


@app.route("/logout")
def logout():
    session.pop("user_info", None)

    return redirect("/login")


@app.route("/api/owned-champions", methods=["GET"])
def get_owned_champions():
    # 获取用户ID
    user_id = session["user_info"]["id"]
    # 这里你需要从数据库中获取用户拥有的英雄列表
    user_heroes = Userchampions.query.filter_by(user_id=user_id).all()
    owned_champions = []
    for hero in user_heroes:
        champion_info = Champions.query.filter_by(id=hero.champion_id).first()

        owned_champions.append(
            {
                "id": champion_info.id,
                "title": champion_info.title,
                "name": champion_info.name,
                "region": champion_info.region,
            }
        )

    return jsonify(owned_champions)


@app.route("/api/owned-skins", methods=["GET"])
def get_owned_skins():
    # 获取用户ID
    user_id = session["user_info"]["id"]
    # 这里你需要从数据库中获取用户拥有的英雄列表
    user_heroes = Userskins.query.filter_by(user_id=user_id).all()

    owned_skins = []
    for skin in user_heroes:
        # 通过skin_id找到皮肤的名字和champion_id
        skin_info = Skins.query.filter_by(id=skin.skin_id).first()
        champion_info = Champions.query.filter_by(id=skin_info.champion_id).first()

        owned_skins.append(
            {
                "id": skin.id,
                "skin_name": skin_info.skin_name,
                "champion_name": champion_info.name,
                "acquisition": skin.acquisition_date,
            }
        )

    return jsonify(owned_skins)


@app.route("/api/all-skins", methods=["GET"])
def get_all_skins():
    # 查询所有皮肤信息
    all_skins = Skins.query.all()

    # 构建皮肤信息列表
    skins_list = []
    for skin in all_skins:
        # 根据 champion_id 找到对应的英雄信息
        champion_info = Champions.query.filter_by(id=skin.champion_id).first()

        skins_list.append(
            {
                "id": skin.id,
                "skin_name": skin.skin_name,
                "champion_name": champion_info.name,
                "price": skin.price,
                "available": skin.available,
            }
        )

    # 返回包含所有皮肤信息的 JSON 响应
    return jsonify(skins_list)


@app.route("/api/all-champions", methods=["GET"])
def get_all_champions():
    # 查询所有英雄信息
    all_champions = Champions.query.all()

    # 构建英雄信息列表
    champions_list = []
    for champion in all_champions:
        champions_list.append(
            {
                "id": champion.id,
                "title": champion.title,
                "name": champion.name,
                "region": champion.region,
                "price_points": champion.price_points,
                "price_blue_essence": champion.price_blue_essence,
            }
        )

    # 返回包含所有英雄信息的 JSON 响应
    return jsonify(champions_list)


@app.route("/is_logged_in", methods=["GET"])
def is_logged_in():
    user_info = session.get("user_info")
    if user_info:
        return jsonify(is_logged_in=True)
    else:
        return jsonify(is_logged_in=False)


@app.route("/update_nickname", methods=["POST"])
def update_nickname():
    if request.method == "POST":
        # 获取用户ID (例如从 session 或 token 中)
        user_id = session["user_info"]["id"]
        # 获取前端发送的新昵称
        new_nickname = request.json.get("nickname")

        # 在数据库中更新用户的昵称
        user = User.query.filter_by(id=user_id).first()
        users = Users.query.filter_by(id=user_id).first()
        if user:
            user.nickname = new_nickname
            users.nickname = new_nickname
            users.points -= 4900
            db.session.commit()
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "message": "User not found"})

    return jsonify({"success": False, "message": "Invalid request method"})


@app.route("/buy-hero", methods=["POST"])
def buy_hero():
    if request.method == "POST":
        # 获取用户ID
        user_id = session["user_info"]["id"]

        # 获取前端传来的数据
        data = request.get_json()
        hero_name = data.get("hero")
        currency = data.get("currency")

        # 查找用户和英雄信息
        user = Users.query.get(user_id)
        hero = Champions.query.filter_by(name=hero_name).first()

        if not user or not hero:
            return jsonify({"success": False, "message": "用户或英雄不存在"})

        # 检查用户是否已经拥有此英雄
        existing_hero = Userchampions.query.filter_by(
            user_id=user_id, champion_id=hero.id
        ).first()
        if existing_hero:
            return jsonify({"success": False, "message": "你已拥有此英雄"})

        # 判断用户是否有足够的资源购买英雄
        if currency == "BE":
            if user.blue_essence < hero.price_blue_essence:
                return jsonify({"success": False, "message": "蓝色精粹不足"})
            user.blue_essence -= hero.price_blue_essence
            amount_spent = hero.price_blue_essence
            currency_enum = "blue_essence"
            hero_price = hero.price_blue_essence
        elif currency == "RP":
            if user.points < hero.price_points:
                return jsonify({"success": False, "message": "点券不足"})
            user.points -= hero.price_points
            amount_spent = hero.price_points
            currency_enum = "points"
            hero_price = hero.price_points
        else:
            return jsonify({"success": False, "message": "无效的货币类型"})

        # 将英雄添加到用户的拥有列表
        new_user_hero = Userchampions(
            user_id=user.id, champion_id=hero.id, acquisition_date=datetime.now()
        )
        db.session.add(new_user_hero)

        # 插入流水记录
        transaction = PlayerTransaction(
            player_id=user.id,
            item_type="hero",
            item_id=hero.id,
            currency=currency_enum,
            amount=amount_spent,
            transaction_time=datetime.now(),
        )
        db.session.add(transaction)
        db.session.commit()

        return jsonify(
            {
                "success": True,
                "message": f"成功购买英雄：{hero_name}",
                "price": hero_price,
            }
        )


@app.route("/buy-skin", methods=["POST"])
def buy_skin():
    if request.method == "POST":
        # 获取用户ID
        user_id = session["user_info"]["id"]

        # 获取前端传来的数据
        data = request.get_json()
        skin_id = data["skin_id"]

        # 查找用户信息
        user = Users.query.get(user_id)
        if not user:
            return jsonify({"success": False, "message": "用户不存在"})

        # 查找皮肤信息
        skin = Skins.query.get(skin_id)
        skin_price = skin.price
        if not skin:
            return jsonify({"success": False, "message": "皮肤不存在"})

        # 检查皮肤是否可购买
        if not skin.available:
            return jsonify({"success": False, "message": "皮肤暂时不可购买"})

        # 检查用户是否拥有该皮肤对应的英雄
        user_hero = Userchampions.query.filter_by(
            user_id=user.id, champion_id=skin.champion_id
        ).first()
        if not user_hero:
            return jsonify({"success": False, "message": "你尚未拥有该皮肤对应的英雄"})

        # 检查用户是否有足够的点券购买皮肤
        if user.points < skin.price:
            return jsonify({"success": False, "message": "点券不足"})

        # 检查用户是否已经拥有此皮肤
        user_skin = Userskins.query.filter_by(user_id=user.id, skin_id=skin.id).first()
        if user_skin:
            return jsonify({"success": False, "message": "你已拥有该皮肤"})

        # 将皮肤添加到用户的拥有列表
        user.points -= skin.price
        user_skin = Userskins(user_id=user.id, skin_id=skin.id)
        db.session.add(user_skin)

        # 插入流水记录
        transaction = PlayerTransaction(
            player_id=user.id,
            item_type="skin",
            item_id=skin.id,
            currency="points",
            amount=skin.price,
            transaction_time=datetime.now(),
        )

        db.session.add(transaction)
        db.session.commit()

        return jsonify(
            {
                "success": True,
                "message": f"成功购买皮肤：{skin.skin_name}",
                "price": skin_price,
            }
        )


@app.route("/add-hero", methods=["POST"])
def add_hero():
    name = request.form["name"]
    title = request.form["title"]
    region = request.form["region"]
    image_file = request.files["image"]

    price_blue_essence = request.form["blue_essence_price"]
    price_points = request.form["rp_price"]

    if image_file and allowed_file(image_file.filename):
        _, file_extension = os.path.splitext(image_file.filename)
        print(file_extension)
        image_path = app.config["champion_UPLOAD_FOLDER"] + "/" + title + file_extension

        print(image_path)
        # 保存图片到指定路径
        image_file.save(image_path)

        # 保存英雄信息到数据库
        new_champion = Champions(
            name=name,
            title=title,
            region=region,
            price_blue_essence=price_blue_essence,
            price_points=price_points,
        )
        db.session.add(new_champion)
        db.session.commit()

        return jsonify({"success": True, "message": f"成功添加英雄: {name}"})
    else:
        return jsonify({"success": False, "message": "文件类型不支持"})


@app.route("/delete-hero", methods=["POST"])
def delete_hero():
    name = request.form["delete_name"]

    # 查找数据库中是否存在该英雄
    champion = Champions.query.filter_by(name=name).first()

    if champion:
        image_filename = f"{champion.title}.webp"
        image_path = os.path.join(app.config["champion_UPLOAD_FOLDER"], image_filename)

        # 删除英雄图片文件
        try:
            os.remove(image_path)
        except OSError as e:
            print(f"删除英雄图片时发生错误: {e}")

        # 删除与该英雄相关的皮肤
        skins_to_delete = Skins.query.filter_by(champion_id=champion.id).all()
        for skin in skins_to_delete:
            # 删除相关的用户皮肤记录
            Userskins.query.filter_by(skin_id=skin.id).delete()
            db.session.delete(skin)

        # 删除英雄记录
        db.session.delete(champion)
        db.session.commit()

        return jsonify({"success": True, "message": f"成功删除英雄: {name}"})
    else:
        return jsonify({"success": False, "message": "未找到该英雄"})


@app.route("/update-hero", methods=["POST"])
def update_hero():
    old_title = request.form["old_title"]
    new_title = request.form.get("new_title")
    new_price_blue_essence = request.form.get("blue_essence_price")
    new_price_points = request.form.get("rp_price")
    image_file = request.files.get("image2")

    # 查找数据库中是否存在该英雄
    champion = Champions.query.filter_by(title=old_title).first()

    if champion:
        # 如果新名字和旧名字不同，检查是否已有英雄使用新名字
        if new_title and new_title != old_title:
            existing_champion = Champions.query.filter_by(title=new_title).first()
            if existing_champion:
                return jsonify({"success": False, "message": "已有英雄使用该名字"})

            # 更新标题
            champion.title = new_title

        # 更新价格
        if new_price_blue_essence:
            champion.price_blue_essence = new_price_blue_essence

        if new_price_points:
            champion.price_points = new_price_points

        # 更新图片
        if image_file:
            # Use the original filename
            original_filename = image_file.filename
            new_image_path = os.path.join(
                app.config["champion_UPLOAD_FOLDER"], original_filename
            )

            try:
                image_file.save(new_image_path)
                print(
                    f"成功更新 {champion.title} 的图片，使用文件名: {original_filename}"
                )
            except Exception as e:
                print(f"保存新图片时出错： {e}")

        db.session.commit()
        return jsonify({"success": True, "message": f"成功更新英雄: {old_title}"})
    else:
        return jsonify({"success": False, "message": "未找到该英雄"})


@app.route("/add-skin", methods=["POST"])
def add_skin():
    name = request.form["name"]
    champion_name = request.form["champion_name"]
    rp_price = request.form["rp_price"]
    available = "available" in request.form
    image_file = request.files["image"]

    if image_file and allowed_file(image_file.filename):
        _, file_extension = os.path.splitext(image_file.filename)
        image_path = (
            app.config["SKIN_UPLOAD_FOLDER"]
            + name
            + " "
            + champion_name
            + file_extension
        )

        image_file.save(image_path)

        # 检查英雄是否存在
        champion_id = get_champion_id(champion_name)
        if champion_id is None:
            return jsonify(
                {"success": False, "message": f"英雄 {champion_name} 不存在"}
            )

        # 保存皮肤信息到数据库
        new_skin = Skins(
            skin_name=name + " " + champion_name,
            champion_id=champion_id,
            price=rp_price,
            available=available,
        )
        db.session.add(new_skin)
        db.session.commit()

        return jsonify({"success": True, "message": f"成功添加皮肤： {name}"})
    else:
        return jsonify({"success": False, "message": "文件类型不支持"})


@app.route("/delete-skin", methods=["POST"])
def delete_skin():
    name = request.form["delete_name"]
    skin = Skins.query.filter_by(skin_name=name).first()

    if skin:
        image_filename = f"{skin.skin_name}.webp"
        image_path = os.path.join(app.config["SKIN_UPLOAD_FOLDER"], image_filename)

        try:
            os.remove(image_path)
        except OSError as e:
            print(f"删除皮肤图片时发生错误: {e}")

        # 删除与该 skin 相关的用户皮肤
        Userskins.query.filter_by(skin_id=skin.id).delete()
        db.session.delete(skin)
        db.session.commit()
        return jsonify({"success": True, "message": f"成功删除皮肤: {name}"})
    else:
        return jsonify({"success": False, "message": "未找到指定的皮肤"})


@app.route("/update-skin", methods=["POST"])
def update_skin():
    old_name = request.form["old_name"]
    skin = Skins.query.filter_by(skin_name=old_name).first()
    image_file2 = request.files["image2"]
    if skin:
        new_name = request.form.get("new_name")
        rp_price = request.form.get("rp_price")
        available = "available" in request.form

        if new_name:
            skin.skin_name = new_name
        if rp_price:
            skin.price = rp_price
        skin.available = available
        if image_file2 and allowed_file(image_file2.filename):
            image_path = os.path.join(
                app.config["SKIN_UPLOAD_FOLDER"], f"{new_name or old_name}.jpg"
            )

            # 保存新的图片
            image_file2.save(image_path)
        db.session.commit()
        return jsonify({"success": True, "message": f"成功更新皮肤: {old_name}"})
    else:
        return jsonify({"success": False, "message": "未找到指定的皮肤"})


@app.route("/api/all-equipments", methods=["GET"])
def get_equipments():
    equipments = Equipment.query.all()
    return jsonify([equipment.to_dict() for equipment in equipments])


@app.route("/add-equipment", methods=["POST"])
def add_equipment():
    name = request.form["name"]
    description = request.form.get("description")
    gold_price = request.form["gold_price"]
    flat_armor_penetration = request.form.get("flat_armor_penetration")
    ability_power = request.form.get("ability_power")
    health = request.form.get("health")
    attack_damage = request.form.get("attack_damage")
    armor = request.form.get("armor")
    magic_resistance = request.form.get("magic_resistance")
    attack_speed = request.form.get("attack_speed")
    critical_chance = request.form.get("critical_chance")
    lifesteal = request.form.get("lifesteal")
    armor_penetration = request.form.get("armor_penetration")
    movement_speed = request.form.get("movement_speed")
    tenacity = request.form.get("tenacity")
    magic_penetration = request.form.get("magic_penetration")
    cooldown_reduction = request.form.get("cooldown_reduction")
    image_file = request.files["image"]

    if image_file and allowed_file(image_file.filename):
        image_path = os.path.join(app.config["EQUIPMENT_UPLOAD_FOLDER"], f"{name}.webp")

        # 保存图片到指定路径
        image_file.save(image_path)

        # 保存装备信息到数据库
        new_equipment = Equipment(
            name=name,
            description=description,
            gold_price=gold_price,
            flat_armor_penetration=flat_armor_penetration,
            ability_power=ability_power,
            health=health,
            attack_damage=attack_damage,
            armor=armor,
            magic_resistance=magic_resistance,
            attack_speed=attack_speed,
            critical_chance=critical_chance,
            lifesteal=lifesteal,
            armor_penetration=armor_penetration,
            movement_speed=movement_speed,
            tenacity=tenacity,
            magic_penetration=magic_penetration,
            cooldown_reduction=cooldown_reduction,
            image_path=image_path,  # 假设Equipments模型有image_path字段
        )
        db.session.add(new_equipment)
        db.session.commit()

        return jsonify({"success": True, "message": f"成功添加装备: {name}"})
    else:
        return jsonify({"success": False, "message": "文件类型不支持或未上传图片"})


@app.route("/delete-equipment", methods=["POST"])
def delete_equipment():
    name = request.form["delete_name"]
    # 查找数据库中是否存在该装备
    equipment = Equipment.query.filter_by(name=name).first()
    if equipment:
        image_path = equipment.image_path
        # 删除装备图片文件
        try:
            os.remove(image_path)
        except OSError as e:
            return jsonify(
                {"success": False, "message": f"删除装备图片时发生错误: {e}"}
            )
        # 删除装备记录
        db.session.delete(equipment)
        db.session.commit()

        return jsonify({"success": True, "message": f"成功删除装备: {name}"})
    else:
        return jsonify({"success": False, "message": "未找到该装备"})


@app.route("/update-equipment", methods=["POST"])
def update_equipment():
    old_name = request.form["old_name"]
    new_name = request.form.get("new_name")
    description = request.form.get("description")
    gold_price = request.form.get("gold_price")
    flat_armor_penetration = request.form.get("flat_armor_penetration")
    ability_power = request.form.get("ability_power")
    health = request.form.get("health")
    attack_damage = request.form.get("attack_damage")
    armor = request.form.get("armor")
    magic_resistance = request.form.get("magic_resistance")
    attack_speed = request.form.get("attack_speed")
    critical_chance = request.form.get("critical_chance")
    lifesteal = request.form.get("lifesteal")
    armor_penetration = request.form.get("armor_penetration")
    movement_speed = request.form.get("movement_speed")
    tenacity = request.form.get("tenacity")
    magic_penetration = request.form.get("magic_penetration")
    cooldown_reduction = request.form.get("cooldown_reduction")
    image_file = request.files.get("image")

    # 查找数据库中是否存在该装备
    equipment = Equipment.query.filter_by(name=old_name).first()

    if equipment:
        if new_name:
            # 检查是否已有装备使用新名字
            existing_equipment = Equipment.query.filter_by(name=new_name).first()
            if existing_equipment:
                return jsonify({"success": False, "message": "已有装备使用该名字"})
            equipment.name = new_name

        if description:
            equipment.description = description

        if gold_price:
            equipment.gold_price = gold_price

        if flat_armor_penetration:
            equipment.flat_armor_penetration = flat_armor_penetration

        if ability_power:
            equipment.ability_power = ability_power

        if health:
            equipment.health = health

        if attack_damage:
            equipment.attack_damage = attack_damage

        if armor:
            equipment.armor = armor

        if magic_resistance:
            equipment.magic_resistance = magic_resistance

        if attack_speed:
            equipment.attack_speed = attack_speed

        if critical_chance:
            equipment.critical_chance = critical_chance

        if lifesteal:
            equipment.lifesteal = lifesteal

        if armor_penetration:
            equipment.armor_penetration = armor_penetration

        if movement_speed:
            equipment.movement_speed = movement_speed

        if tenacity:
            equipment.tenacity = tenacity

        if magic_penetration:
            equipment.magic_penetration = magic_penetration

        if cooldown_reduction:
            equipment.cooldown_reduction = cooldown_reduction

        if image_file and allowed_file(image_file.filename):
            image_path = os.path.join(
                app.config["EQUIPMENT_UPLOAD_FOLDER"], f"{new_name or old_name}.webp"
            )

            # 保存新的图片
            image_file.save(image_path)

        db.session.commit()
        return jsonify({"success": True, "message": f"成功更新装备: {old_name}"})
    else:
        return jsonify({"success": False, "message": "未找到该装备"})


@app.route("/api/players", methods=["GET"])
def get_players():
    # 查询数据库中的所有用户
    players = User.query.all()
    # 构建要返回的数据列表
    players_data = []

    for player in players:
        users = Users.query.filter_by(id=player.id).first()
        avatar = Avatars.query.filter_by(id=users.avatar_id).first()
        player_info = {
            "id": player.id,
            "nickname": player.nickname,
            "nickname_code": users.nickname_code,
            "email": player.email,
            "join_time": player.join_time.strftime("%Y-%m-%d %H:%M:%S"),
            "manager": player.manager,
            "avatar_name": avatar.name,
        }
        players_data.append(player_info)

    # 返回JSON格式的玩家数据
    return jsonify(players_data)


@app.route("/api/game_data", methods=["GET"])
def get_game():

    game_Data = get_game_data()
    # 返回JSON格式的玩家数据
    return jsonify(game_Data)


@app.route("/api/check_admin_permission", methods=["GET"])
def check_admin_permission():
    user_id = session["user_info"]["id"]
    user = User.query.filter_by(id=user_id).first()
    if user and user.can_grant_admin:
        return jsonify({"can_grant_admin": True})
    else:
        return jsonify({"can_grant_admin": False})


@app.route("/api/grant_admin", methods=["POST"])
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


@app.route("/api/revoke_admin", methods=["POST"])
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


def get_champion_id(champion_name):
    champion = Champions.query.filter_by(name=champion_name).first()
    return champion.id if champion else None


if __name__ == "__main__":
    app.run(debug=True, threaded=True)

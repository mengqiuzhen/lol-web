from .exts import db  # 从当前模块导入已初始化的 db 对象
from datetime import datetime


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

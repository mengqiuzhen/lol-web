from flask import Blueprint

from flask import (
    render_template,
    flash,
    request,
    jsonify,
    redirect,
    session,
)

from datetime import datetime


from sqlalchemy.exc import SQLAlchemyError
from app import db
from app.models import (
    User,
    Champions,
    Users,
    Avatars,
    Skins,
    PlayerTransaction,
    SummonerSkills,
    Equipment,
    Userskins,
    Userchampions,
    Runes,
    GameStats,
    Game,
)  # 导入User模型

main = Blueprint("main", __name__)


def get_champion_id(champion_name):
    champion = Champions.query.filter_by(name=champion_name).first()
    return champion.id if champion else None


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


@main.route("/")
def index():
    user_info = session.get("user_info")
    if user_info:
        return render_template("index.html", is_logged_in=True)
    else:
        return render_template("index.html", is_logged_in=False)


@main.route("/dashboard")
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


@main.route("/single_user_gamestats")
def single_user_gamestats():
    if "user_info" not in session:
        return redirect("/login")
    return render_template("single_user_gamestats.html")


@main.route("/shop")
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


@main.route("/collection")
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


@main.route("/player_trade_record")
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


@main.route("/recharge", methods=["POST"])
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


@main.route("/api/rune-pages", methods=["GET"])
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


@main.route("/api/single_user_gamestats", methods=["GET"])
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


@main.route("/api/avatars", methods=["GET"])
def get_avatars():
    try:
        avatars = Avatars.query.all()
        avatar_list = [{"id": avatar.id, "name": avatar.name} for avatar in avatars]
        print(avatar_list)
        return jsonify(avatar_list)
    except SQLAlchemyError as e:
        return jsonify({"success": False, "message": str(e)}), 500


@main.route("/update_avatar", methods=["POST"])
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


@main.route("/api/champion_skins", methods=["GET"])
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


@main.route("/api/runes", methods=["GET"])
def get_runes():
    try:
        runes = Runes.query.all()
        runes_list = [rune.to_dict() for rune in runes]
        return jsonify({"runes": runes_list})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@main.route("/api/summoner-skills", methods=["GET"])
def get_summoner_skills():
    skills = SummonerSkills.query.all()
    skill_list = [{"id": skill.id, "name": skill.name} for skill in skills]

    return jsonify({"skills": skill_list})


@main.route("/api/equipment", methods=["GET"])
def get_equipment():
    equipment = Equipment.query.all()
    equipment_list = [{"id": eq.id, "name": eq.name} for eq in equipment]
    return jsonify({"equipment": equipment_list})


@main.route("/api/owned-champions", methods=["GET"])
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


@main.route("/api/owned-skins", methods=["GET"])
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


@main.route("/api/all-skins", methods=["GET"])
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


@main.route("/api/all-champions", methods=["GET"])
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


@main.route("/update_nickname", methods=["POST"])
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


@main.route("/buy-hero", methods=["POST"])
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


@main.route("/buy-skin", methods=["POST"])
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


@main.route("/api/all-equipments", methods=["GET"])
def get_equipments():
    equipments = Equipment.query.all()
    return jsonify([equipment.to_dict() for equipment in equipments])

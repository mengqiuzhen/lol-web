from flask import Blueprint

import traceback

from flask import (
    current_app,
    render_template,
    flash,
    request,
    jsonify,
    redirect,
    session,
    url_for,
)

from datetime import datetime

import os

from werkzeug.utils import secure_filename

from ..models import (
    User,
    PlayerTransaction,
    Champions,
    Skins,
    Users,
    GameStats,
    SummonerSkills,
    Equipment,
    Avatars,
    Runes,
    Userskins,
    Game,
)

manage = Blueprint("manage", __name__)
from .. import db


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in current_app.config["ALLOWED_EXTENSIONS"]
    )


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


def get_champion_id(champion_name):
    champion = Champions.query.filter_by(name=champion_name).first()
    return champion.id if champion else None


@manage.route("/gamestats_display")
def gamestats_display():
    if "user_info" not in session:
        return redirect("/login")
    return render_template("gamestats_display.html")


@manage.route("/manage_avatar")
def manage_avatar():
    if "user_info" not in session:
        return redirect("/login")
    return render_template("manage_avatar.html")


@manage.route("/manage-champions")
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


@manage.route("/add-hero-form", methods=["GET"])
def add_hero_form():
    return render_template("manage_champions.html")


@manage.route("/players_trade_record")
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


@manage.route("/manage-equipments")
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


@manage.route("/manage_game")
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


@manage.route("/manage-skins")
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


@manage.route("/input_game")
def input_game():
    if "user_info" not in session:
        return redirect("/login")
    user_id = session["user_info"]["id"]
    return render_template("input_game.html", user_id=user_id)


@manage.route("/api/gamestats", methods=["GET"])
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


@manage.route("/add-avatar", methods=["POST"])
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
        file_path = os.path.join(
            current_app.config["avatars_UPLOAD_FOLDER"], saved_filename
        )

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


@manage.route("/api/add-game-stats", methods=["POST"])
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


@manage.route("/add-hero", methods=["POST"])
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
        image_path = (
            current_app.config["champion_UPLOAD_FOLDER"] + "/" + title + file_extension
        )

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


@manage.route("/delete-hero", methods=["POST"])
def delete_hero():
    name = request.form["delete_name"]

    # 查找数据库中是否存在该英雄
    champion = Champions.query.filter_by(name=name).first()

    if champion:
        image_filename = f"{champion.title}.webp"
        image_path = os.path.join(
            current_app.config["champion_UPLOAD_FOLDER"], image_filename
        )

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


@manage.route("/update-hero", methods=["POST"])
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
                current_app.config["champion_UPLOAD_FOLDER"], original_filename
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


@manage.route("/add-skin", methods=["POST"])
def add_skin():
    name = request.form["name"]
    champion_name = request.form["champion_name"]
    rp_price = request.form["rp_price"]
    available = "available" in request.form
    image_file = request.files["image"]

    if image_file and allowed_file(image_file.filename):
        _, file_extension = os.path.splitext(image_file.filename)
        image_path = (
            current_app.config["SKIN_UPLOAD_FOLDER"]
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


@manage.route("/delete-skin", methods=["POST"])
def delete_skin():
    name = request.form["delete_name"]
    skin = Skins.query.filter_by(skin_name=name).first()

    if skin:
        image_filename = f"{skin.skin_name}.webp"
        image_path = os.path.join(
            current_app.config["SKIN_UPLOAD_FOLDER"], image_filename
        )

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


@manage.route("/update-skin", methods=["POST"])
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
                current_app.config["SKIN_UPLOAD_FOLDER"], f"{new_name or old_name}.jpg"
            )

            # 保存新的图片
            image_file2.save(image_path)
        db.session.commit()
        return jsonify({"success": True, "message": f"成功更新皮肤: {old_name}"})
    else:
        return jsonify({"success": False, "message": "未找到指定的皮肤"})


@manage.route("/add-equipment", methods=["POST"])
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
        image_path = os.path.join(
            current_app.config["EQUIPMENT_UPLOAD_FOLDER"], f"{name}.webp"
        )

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


@manage.route("/delete-equipment", methods=["POST"])
def delete_equipment():
    name = request.form["delete_name"]
    # 查找数据库中是否存在该装备
    equipment = Equipment.query.filter_by(name=name).first()
    if equipment:
        image_filename = f"{equipment.name}.png"
        image_path = os.path.join(
            current_app.config["EQUIPMENT_UPLOAD_FOLDER"], image_filename
        )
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


@manage.route("/update-equipment", methods=["POST"])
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
                current_app.config["EQUIPMENT_UPLOAD_FOLDER"],
                f"{new_name or old_name}.webp",
            )

            # 保存新的图片
            image_file.save(image_path)

        db.session.commit()
        return jsonify({"success": True, "message": f"成功更新装备: {old_name}"})
    else:
        return jsonify({"success": False, "message": "未找到该装备"})


@manage.route("/api/players", methods=["GET"])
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


@manage.route("/api/game_data", methods=["GET"])
def get_game():

    game_Data = get_game_data()
    # 返回JSON格式的玩家数据
    return jsonify(game_Data)

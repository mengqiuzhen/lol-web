# app/views/__init__.py
from flask import Blueprint

# 导入具体的视图函数
from .account import ac as account_blueprint

from .main import main as main_blueprint
from .manage_game import manage as manage_blueprint
from .sup_manage import sup as sup_manage_blueprint

# 创建一个主蓝图，用于注册所有子蓝图
views = Blueprint("views", __name__)

# 注册各子蓝图
views.register_blueprint(main_blueprint, url_prefix="/")
views.register_blueprint(manage_blueprint, url_prefix="/")
views.register_blueprint(sup_manage_blueprint, url_prefix="/")
views.register_blueprint(account_blueprint, url_prefix="/")

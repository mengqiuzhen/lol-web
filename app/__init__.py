# app/__init__.py
from flask import Flask
from flask_migrate import Migrate
from flask_cors import CORS
from .exts import db, mail  # 从 exts 中导入

migrate = Migrate()


def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__, template_folder="templates")
    app.config.from_object(config_class)

    # Initialize extensions first
    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    CORS(app)

    # Register blueprints after all extensions are initialized
    from .views import views

    app.register_blueprint(views)

    return app

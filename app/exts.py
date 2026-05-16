from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail

# 不需要传入app
mail = Mail()
db = SQLAlchemy()

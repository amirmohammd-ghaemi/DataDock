from flask import Flask
from app.routes.auth import auth_bp
from app.extensions import db, login_manager
from app.routes.main import main_bp
from app import models
from app.routes.imports import csvblueprint




def create_app():
    app=Flask(__name__)
    app.config["SECRET_KEY"]="my-secret-key"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///datadock.db"
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view="auth.login"
    login_manager.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(csvblueprint)
    with app.app_context():
        db.create_all()

    return app



@login_manager.user_loader
def load_user(user_id):
    return db.session.get(models.User, int(user_id))
from flask import Flask
from config import Config
from flask_mail import Mail


mail=Mail()

def create_app():
    app=Flask(__name__)

    app.config.from_object(Config)

    mail.init_app(app)

    from app.routes.email import email_bp

    app.register_blueprint(email_bp)

    return app
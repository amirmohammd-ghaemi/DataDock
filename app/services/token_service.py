from itsdangerous import (
    URLSafeTimedSerializer,
    BadSignature, 
    SignatureExpired
)
from flask import current_app
from app.models import User
from app.extensions import db


def generate_reset_token(user):
    serializer=URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )

    token=serializer.dumps(
        {
            "user_id": user.id,
            "password_hash": user.password
        },
        salt="password-reset"
    )

    return token



def verify_reset_token(token):
    serializer=URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )
    try:
        data= serializer.loads(
            token,
            salt="password-reset",
            max_age=1800
        )
    except (BadSignature, SignatureExpired):
        return None
    user=db.session.get(User, data["user_id"])

    if not user:
        return None

    if user.password != data["password_hash"]:
        return None

    return user
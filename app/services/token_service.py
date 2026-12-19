
import secrets

from itsdangerous import URLSafeTimedSerializer, BadData
from flask import current_app

from app.models import User
from app.extensions import db


TOKEN_SALT = "password-reset"
TOKEN_MAX_AGE = 1800


def generate_reset_token(user):
    reset_token_id = secrets.token_urlsafe(32)

    user.reset_token_id = reset_token_id

    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )

    token_data = {
        "user_id": user.id,
        "reset_token_id": reset_token_id
    }

    return serializer.dumps(
        token_data,
        salt=TOKEN_SALT
    )


def verify_reset_token(token):
    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )

    try:
        data = serializer.loads(
            token,
            salt=TOKEN_SALT,
            max_age=TOKEN_MAX_AGE
        )

    except (BadData, TypeError, ValueError):
        return None

    if not isinstance(data, dict):
        return None

    user_id = data.get("user_id")
    reset_token_id = data.get("reset_token_id")

    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or not isinstance(reset_token_id, str)
    ):
        return None

    user = db.session.get(User, user_id)

    if not user:
        return None

    if user.reset_token_id != reset_token_id:
        return None

    return user

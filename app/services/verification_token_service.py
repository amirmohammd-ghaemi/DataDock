from itsdangerous import URLSafeSerializer, BadData
from flask import current_app
from app.models import User
from app.extensions import db


TOKEN_SALT="email-verification"
TOKEN_MAX_AGE=1800

def generate_verification_token(user):
    serializer=URLSafeSerializer(
        current_app.config["SECRET_KEY"]
    )
    token_data={
        "user_id":user.id,
        "email":user.email
    }

    return serializer.dumps(
        token_data,
        salt=TOKEN_SALT
    )


def verify_email_token(token):
    serializer=URLSafeSerializer(
        current_app.config["SECRET_KEY"]
    )
    try:
        data=serializer.loads(
            token,
            salt=TOKEN_SALT,
            max_age=TOKEN_MAX_AGE
        )
    except (BadData,TypeError,ValueError):
        return None
    
    if not isinstance(data,dict):
        return None
    user_id=data.get("user_id")
    email=data.get("email")
    if(
        not isinstance(user_id,int)
        or isinstance(user_id,bool)
        or not isinstance(email,str)
    ):
        return None

    user=db.session.get(User,user_id)
    if not user:
        return None
    
    if user.email !=email:
        return None

    if user.email_verified:
        return None

    return user
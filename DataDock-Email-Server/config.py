import os
from dotenv import load_dotenv

BASE_DIR=os.path.abspath(os.path.dirname(__file__))

load_dotenv(os.path.join(BASE_DIR,".env"))

class Config:
    SECRET_KEY=os.getenv("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY is not configured")


    MAIL_SERVER="smtp.gmail.com"
    MAIL_PORT=587
    MAIL_USE_TLS=True
    MAIL_USE_SSL=False
    MAIL_SUPPRESS_SEND=False

    ALLOWED_ACTION_HOSTS=[
        "localhost",
        "127.0.0.1"
    ]

    MAIL_USERNAME=os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD")

    MAIL_DEFAULT_SENDER=os.getenv(
        "MAIL_DEFAULT_SENDER",
        MAIL_USERNAME
    )

    API_SECRET_KEY=os.getenv("API_SECRET_KEY")
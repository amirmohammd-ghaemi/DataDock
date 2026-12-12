
import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)


class Config:
    
    GOOGLE_REDIRECT_URI = "http://127.0.0.1:5000/oauth2callback"

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = "sqlite:///datadock.db"

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

    GOOGLE_CLIENT_SECRETS_FILE = os.path.join(
        BASE_DIR, "credentials.json"
    )

    GOOGLE_TOKEN_FILE = os.path.join(
        BASE_DIR, "token.json"
    )

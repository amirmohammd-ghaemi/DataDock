import secrets
from flask import current_app

def verify_api_key(api_key):
    expected_key=current_app.config.get("API_SECRET_KEY")

    if not api_key or not expected_key:
        return False
    
    return secrets.compare_digest(
        api_key,
        expected_key
    )
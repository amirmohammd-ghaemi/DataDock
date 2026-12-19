
import requests
from flask import current_app


def send_email_via_api(
    email_type,
    recipient,
    username,
    action_url
):
    api_url = current_app.config.get("MAIL_API_URL")
    api_key = current_app.config.get("MAIL_API_KEY")

    if not api_url or not api_key:
        current_app.logger.error(
            "Email API configuration is missing"
        )
        return False

    endpoint = f"{api_url.rstrip('/')}/v1/email/send/"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "type": email_type,
        "recipient": recipient,
        "username": username,
        "action_url": action_url
    }

    try:
        current_app.logger.info("Email API endpoint: %s", endpoint)
        response = requests.post(
            endpoint,
            json=payload,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        if not response.json().get("success"):
            return False

        return True

    except (requests.RequestException, ValueError):
        current_app.logger.exception(
            "Email API request failed"
        )
        return False

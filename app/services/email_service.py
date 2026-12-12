
import os
import base64

from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from flask import current_app


SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def send_mail(subject, recipient, body):

    token_path = current_app.config["GOOGLE_TOKEN_FILE"]

    if not os.path.exists(token_path):
        current_app.logger.warning(
            "Email not sent: Google account is not connected."
        )
        return False

    credentials = Credentials.from_authorized_user_file(
        token_path,
        SCOPES
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

        with open(token_path, "w", encoding="utf-8") as token_file:
            token_file.write(credentials.to_json())

    if not credentials.valid:
        raise RuntimeError("Google credentials are invalid.")

    service = build(
        "gmail",
        "v1",
        credentials=credentials
    )

    message = MIMEText(body)
    message["to"] = recipient
    message["subject"] = subject

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    message_body = {"raw": encoded_message}

    service.users().messages().send(
        userId="me",
        body=message_body
    ).execute()

    return True

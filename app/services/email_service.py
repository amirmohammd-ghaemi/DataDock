
import smtplib
from email.message import EmailMessage
from app.services.email_client import send_email_via_api
from flask import current_app


def send_mail(subject, recipient, body, *,email_type=None,username=None,action_url=None):
    mail_mode = current_app.config.get("MAIL_MODE", "console")

    # Local development mode
    if mail_mode == "console":
        current_app.logger.info(
            "Development email for %s:\nSubject: %s\n\n%s",
            recipient,
            subject,
            body
        )
        return True

    # Gmail SMTP mode
    if mail_mode == "gmail":
        username = current_app.config.get("MAIL_USERNAME")
        password = current_app.config.get("MAIL_PASSWORD")
        sender = current_app.config.get(
            "MAIL_DEFAULT_SENDER", username
        )

        if not username or not password:
            current_app.logger.error(
                "SMTP credentials are missing."
            )
            return False

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = sender
        message["To"] = recipient
        message.set_content(body)


        try:
            with smtplib.SMTP(
                "smtp.gmail.com", 587, timeout=30
            ) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()

                server.login(username, password)
                server.send_message(message)

            current_app.logger.info(
                "Email sent successfully to %s", recipient
            )
            return True

        except (smtplib.SMTPException, OSError):
            current_app.logger.exception(
                "Email sending failed."
            )
            return False

    if mail_mode=="api":
        if not all((email_type, username, action_url)):
            current_app.logger.error(
                "Missing required email API parameters"
            )
            return False
        
        return send_email_via_api(
            email_type=email_type,
            recipient=recipient,
            username=username,
            action_url=action_url
        )






    current_app.logger.error(
        "Unknown MAIL_MODE: %s", mail_mode
    )
    return False

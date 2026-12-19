from flask import current_app, render_template
from flask_mail import Message
from app import mail

def send_email(recipient, subject, html_body):
    try:
        message=Message(
            subject=subject,
            recipients=[recipient],
            html=html_body
        )

        mail.send(message)

        current_app.logger.info(
            "Email sent successfully to %s",
            recipient
        )

        return True

    except Exception:
        current_app.logger.exception(
            "Failed to send email to %s",
            recipient
        )

        return False
    






def send_templated_email(email_type, recipient, username, action_url):
    templates = {
        "verification": {
            "subject": "Verify your DataDock Account",
            "template": "verification_email.html"
        },
        "password_reset": {
            "subject": "DataDock Password Reset",
            "template": "password_reset_email.html"
        }
    }

    email_config = templates.get(email_type)

    if not email_config:
        current_app.logger.error(
            "Invalid email type: %s", email_type
        )
        return False

    try:
        html_body = render_template(
            email_config["template"],
            username=username,
            action_url=action_url
        )

        return send_email(
            recipient=recipient,
            subject=email_config["subject"],
            html_body=html_body
        )

    except Exception:
        current_app.logger.exception(
            "Failed to render email template."
        )
        return False

from flask import Blueprint, jsonify, request, current_app
from app.services.auth_service import verify_api_key
from app.services.email_service import send_templated_email
from email_validator import validate_email, EmailNotValidError
from urllib.parse import urlparse




email_bp = Blueprint(
    "email",
    __name__,
    url_prefix="/v1/email"
)


@email_bp.route("/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "message": "DataDock Email API is running."
    }), 200


def require_api_key():
    auth_header=request.headers.get("Authorization","")
    if not auth_header.startswith("Bearer "):
        current_app.logger.warning("API key header is missing or invalid")
        return False
    api_key=auth_header.split(" ", 1)[1].strip()

    expected_key=current_app.config.get("API_SECRET_KEY")

    if not expected_key:
        current_app.logger.error("API_SECRET_KEY is not loaded.")
        return False

    if not verify_api_key(api_key):
        current_app.logger.warning("API key does not match.")

    current_app.logger.info("API ey verified successfully.")
    return True




@email_bp.route("/send/", methods=["POST"])
def send_email():
    if not require_api_key():
        return jsonify({
            "success" : False,
            "message" : "Unauthorized."
        }),401

    data=request.get_json(silent=True)
    if not data:
        return jsonify({
            "success": False,
            "message" : "Invalid JSON payload."
        }),400

    email_type=data.get("type")
    recipient=data.get("recipient")
    username=data.get("username")
    action_url=data.get("action_url")

    try:
        validated_email = validate_email(
            recipient,
            check_deliverability=False
        )
        recipient = validated_email.normalized

    except (EmailNotValidError, TypeError):
        return jsonify({
            "success": False,
            "message": "Invalid email address."
        }), 400

    if email_type not in ("verification", "password_reset"):
        return jsonify({
            "success" : False,
            "message" : "Invalid email type."
        }),400


    parsed_url=urlparse(action_url)
    allowed_hosts=current_app.config.get(
        "ALLOWED_ACTION_HOSTS",[]
    )

    if(
        parsed_url.scheme !="http"
        or parsed_url.hostname not in allowed_hosts
        or parsed_url.port not in(None, 5000)
        or parsed_url.username
        or parsed_url.password
    ):
        return jsonify({
            "success": False,
            "message": "Invalid action URL."
        }),400


    if not all((recipient,username, action_url)):
        return jsonify({
            "success" : False,
            "message" : "Missing required fields."
        }),400

    sent=send_templated_email(
        email_type=email_type,
        recipient=recipient,
        username=username,
        action_url=action_url
    )

    if not sent:
        return jsonify({
            "success" : False,
            "message" : "Email sending failed."
        }),500

    return jsonify({
        "success" : True,
        "message" : "Email sent successfully."
    }),200
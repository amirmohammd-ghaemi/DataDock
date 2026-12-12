from flask import Blueprint, request, redirect, flash, url_for, render_template, current_app, session
from google_auth_oauthlib.flow import Flow
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import User
from flask_login import login_user, logout_user, login_required
from app.services.email_service import send_mail
from app.services.token_service import generate_reset_token, verify_reset_token


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")
        email = request.form.get("email", "").strip().lower()
        if not username or not password or not email:
            flash("you must fill all of the fileds", "error")
            return redirect(url_for("auth.register"))
        if not email.lower().endswith("@gmail.com"):
            flash("Please enter a valid Gmail address.", "error")
            return redirect(url_for("auth.register"))
        if len(password) < 8:
            flash("Password must be at least 8 charachters", "error")
            return redirect(url_for("auth.register"))
        existing_user = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email=email).first()
        if not existing_user:
            if not existing_email:
                password = generate_password_hash(password)
                new_user = User(
                    username=username,
                    email=email,
                    password=password
                )
                db.session.add(new_user)
                db.session.commit()
                flash("you registerd successfully", "success")
                return redirect(url_for("auth.login"))
            flash("This email you registerd before please Enter another Email", "error")
            return redirect(url_for("auth.register"))
        flash("you have account please login", "error")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            flash("you login successfully", "success")
            login_user(user)
            return redirect(url_for("main.home"))
        flash("sorry we couldn't find your account please try another one", "error")
        return redirect(url_for("auth.login"))
    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@auth_bp.route("/authorize")
@login_required
def authorize():
    flow = Flow.from_client_secrets_file(
        current_app.config["GOOGLE_CLIENT_SECRETS_FILE"],
        scopes=["https://www.googleapis.com/auth/gmail.send"]
    )

    flow.redirect_uri = current_app.config["GOOGLE_REDIRECT_URI"]

    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent select_account",
        code_challenge_method="S256"
    )

    session["oauth_state"] = state
    session["oauth_code_verifier"] = flow.code_verifier

    return redirect(authorization_url)


@auth_bp.route("/oauth2callback")
def oauth2callback():
    state = session.get("oauth_state")
    code_verifier = session.get("oauth_code_verifier")

    if not state:
        return "OAuth state is missing.", 400

    flow = Flow.from_client_secrets_file(
        current_app.config["GOOGLE_CLIENT_SECRETS_FILE"],
        scopes=["https://www.googleapis.com/auth/gmail.send"],
        state=state,
        code_verifier=code_verifier
    )

    flow.redirect_uri = current_app.config["GOOGLE_REDIRECT_URI"]

    try:
        flow.fetch_token(authorization_response=request.url)

        credentials = flow.credentials

        token_path = current_app.config["GOOGLE_TOKEN_FILE"]

        with open(token_path, "w", encoding="utf-8") as token_file:
            token_file.write(credentials.to_json())

        session.pop("oauth_state", None)

        return "Google account connected successfully!"

    except Exception as error:
        print("OAUTH ERROR:", type(error).__name__, str(error))
        return "Google authorization failed.", 500


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()

        if not email:
            flash("Please enter your email address.", "error")
            return redirect(url_for("auth.forgot_password"))

        user = User.query.filter_by(email=email).first()

        if not user:
            flash(
                "If this email is registered, you will receive a reset link.",
                "info"
            )
            return redirect(url_for("auth.forgot_password"))

        token = generate_reset_token(user)

        reset_url = url_for(
            "auth.reset_password",
            token=token,
            _external=True
        )

        try:
            email_sent = send_mail(
                subject="DataDock Password Reset",
                recipient=email,
                body=f"""
Hello {user.username},

We received a request to reset your DataDock password.

Use the link below to reset your password:

{reset_url}

This link expires in 30 minutes.

If you did not request this change, you can ignore this email.
"""
            )

            if email_sent:
                flash("Password reset email sent successfully.", "success")
            else:
                flash(
                    "Email service is not configured. Please contact the administrator.",
                    "error"
                )

        except Exception:
            current_app.logger.exception("Password reset email failed.")
            flash("Could not send the password reset email.", "error")

        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    user = verify_reset_token(token)
    if not user:
        flash("This password reset link is invalid or expired", "error")
        return redirect(url_for("auth.login"))
    if request.method == "POST":
        new_password = request.form.get("new-password", "").strip()
        conform_password = request.form.get("confirm-password", "").strip()
        if not new_password or not conform_password:
            flash("Please filed up all of the fileds", "error")
            return redirect(url_for("auth.reset_password"))

        if new_password != conform_password:
            flash("Password do not match.", "error")
            return redirect(url_for("auth.reset_password", token=token))

        if len(new_password) < 8:
            flash("Password must contain at least 8 characters", "error")
            return redirect(url_for("auth.reset_password", token=token))

        user.password = generate_password_hash(new_password)

        db.session.commit()

        flash("Your password has been reset successfully", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", token=token)

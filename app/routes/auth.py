
from flask import (
    Blueprint,
    request,
    redirect,
    flash,
    url_for,
    render_template,
    current_app
)

from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import User
from flask_login import login_user, logout_user, login_required, current_user

from app.services.email_service import send_mail
from app.services.token_service import (
    generate_reset_token,
    verify_reset_token
)
from datetime import datetime, timezone
from app.services.verification_token_service import (
    generate_verification_token,
    verify_email_token
)


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")
        email = request.form.get("email", "").strip().lower()

        if not username or not password or not email:
            flash("You must fill all of the fields.", "error")
            return redirect(url_for("auth.register"))

        if not email.endswith("@gmail.com"):
            flash("Please enter a valid Gmail address.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email=email).first()

        if existing_user:
            flash("You already have an account. Please login.", "error")
            return redirect(url_for("auth.login"))

        if existing_email:
            flash(
                "This email is already registered. Please enter another email.",
                "error"
            )
            return redirect(url_for("auth.register"))

        new_user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            email_verified=False
        )

        db.session.add(new_user)
        db.session.commit()

        token = generate_verification_token(new_user)

        verification_url = url_for(
            "auth.verify",
            token=token,
            _external=True
        )

        email_body = f"""
Hello {new_user.username},

Welcome to DataDock!

Please verify your email address by clicking the link below:

{verification_url}

This link expires in 30 minutes.

If you did not create this account, you can ignore this email.
"""

        try:
            email_sent = send_mail(
                subject="Verify Your DataDock Account",
                recipient=email,
                body=email_body,
                email_type="verification",
                username=new_user.username,
                action_url=verification_url
            )

            if email_sent:
                flash(
                    "Registration successful! Please check your email to verify your account.",
                    "success"
                )
            else:
                flash(
                    "Your account was created, but the verification email could not be sent.",
                    "error"
                )

        except Exception:
            current_app.logger.exception(
                "Email verification message failed."
            )
            flash(
                "Your account was created, but the verification email could not be sent.",
                "error"
            )

        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            if not user.email_verified:
                flash(
                "Please verify your email address before logging in.",
                "warning"
                )
                return redirect(url_for("auth.login"))
            login_user(user)
            flash("You logged in successfully.", "success")
            return redirect(url_for("main.home"))

        flash("Sorry, we couldn't find your account. Please try again.", "error")
        return redirect(url_for("auth.login"))

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You logged out successfully.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        current_app.logger.info(
            "Password reset request received | email_present=%s",
            bool(email)
        )

        if not email:
            flash("Please enter your email address.", "error")
            return redirect(url_for("auth.forgot_password"))

        user = User.query.filter_by(email=email).first()

        current_app.logger.info(
            "Password reset user lookup | user_found=%s",
            user is not None
        )
        if not user:
            flash(
                "If this email is registered, you will receive a reset link.",
                "info"
            )
            return redirect(url_for("auth.forgot_password"))

        token = generate_reset_token(user)
        db.session.commit()

        reset_url = url_for(
            "auth.reset_password",
            token=token,
            _external=True
        )

        email_body = f"""
Hello {user.username},

We received a request to reset your DataDock password.

Use the link below to reset your password:

{reset_url}

This link expires in 30 minutes.

If you did not request this change, you can ignore this email.
"""

        try:
            email_sent = send_mail(
                subject="DataDock Password Reset",
                recipient=email,
                body=email_body,
                email_type="password_reset",
                username=user.username,
                action_url=reset_url
            )

            if email_sent:
                if current_app.config.get("MAIL_MODE") == "console":
                    flash(
                        "Development mode: reset link logged to console.",
                        "info"
                    )
                else:
                    flash(
                        "Password reset email sent successfully.",
                        "success"
                    )
            else:
                flash(
                    "Email service is not configured. Please contact the administrator.",
                    "error"
                )

        except Exception:
            current_app.logger.exception(
                "Password reset email failed."
            )
            flash(
                "Could not send the password reset email.",
                "error"
            )

        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    user = verify_reset_token(token)

    if not user:
        flash("This password reset link is invalid or expired.", "error")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        new_password = request.form.get("new-password", "").strip()
        confirm_password = request.form.get("confirm-password", "").strip()

        if not new_password or not confirm_password:
            flash("Please fill in all fields.", "error")
            return redirect(
                url_for("auth.reset_password", token=token)
            )

        if new_password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(
                url_for("auth.reset_password", token=token)
            )

        if len(new_password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "error"
            )
            return redirect(
                url_for("auth.reset_password", token=token)
            )

        user.password = generate_password_hash(new_password)
        user.reset_token_id=None
        db.session.commit()

        flash("Your password has been reset successfully.", "success")
        return redirect(url_for("auth.login"))

    return render_template(
        "auth/reset_password.html",
        token=token
    )




@auth_bp.route("/verify/<token>")
def verify(token):
    user=verify_email_token(token)

    if not user:
       return render_template(
        "auth/email_verified.html",
        status="error"
       )
    user.email_verified=True
    user.email_verified_at=datetime.now(timezone.utc)
    db.session.commit()
    return render_template(
        "auth/email_verified.html",
        status="success"
    )




@auth_bp.route("/resend-verification", methods=["GET","POST"])
def resend_verification():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower()
        user=User.query.filter_by(email=email).first()
        if not user:
            flash("If this email is registred, a verification link will be sent","info")
            return redirect(url_for("auth.login"))
        
        token=generate_verification_token(user)
        verification_url=url_for(
            "auth.verify",
            token=token,
            _external=True
        )

        email_body=f"""
    Hello {user.username},

    Please verify your DataDock account using this link:

    {verification_url}

    This link expires in 30 minutes.
    """

        try:
            email_sent=send_mail(
                subject="Verify Your DataDock Account",
                recipient=email,
                body=email_body,
                email_type="verification",
                username=user.username,
                action_url=verification_url
            )

            if email_sent:
                flash("Verification email sent successfully.","success")
            else:
                flash("Could not send verification email.","error")
        
        except:
            current_app.logger.exception("Verification email resend failed")
            flash("Could not send verification email.","error")
        
        return redirect(url_for("auth.login"))
    
    return render_template("auth/resend_verification.html")










@auth_bp.route("/delete-account", methods=["GET", "POST"])
@login_required
def delete_account():
    if request.method=="POST":
        password=request.form.get("password","")

        if not check_password_hash(current_user.password,password):
            flash("Incorrect password.","error")
            return redirect(url_for("auth.delete_account"))
    
    return render_template("auth/delete_account.html")
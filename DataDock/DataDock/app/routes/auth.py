from flask import Blueprint, request, redirect, flash, url_for, render_template
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import User
from flask_login import login_user, logout_user, login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password")
        email = request.form.get("email","").strip().lower()
        if not username or not password or not email:
            flash("you must fill all of the fileds", "error")
            return redirect(url_for("auth.register"))
        if not email.lower().endswith("@gmail.com"):
            flash("Please enter a valid Gmail address.", "error")
            return redirect(url_for("auth.register"))
        if len(password)<8:
            flash("Password must be at least 8 charachters","error")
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
        flash("sorry we couldn't find your account please try another one","error")
        return redirect(url_for("auth.login"))
    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

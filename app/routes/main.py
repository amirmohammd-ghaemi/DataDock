from flask import Blueprint, render_template, redirect, url_for, current_app, flash, request, Response
from flask_login import login_required, current_user
from app.models import Import,User
from app.extensions import db
from PIL import Image
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def home():
    imports = Import.query.filter_by(user_id=current_user.id).order_by(
        Import.created_at.desc()).all()
    successfuls = Import.query.filter_by(
        user_id=current_user.id, status="completed").all()
    faileds = Import.query.filter_by(
        user_id=current_user.id, status="failed").all()
    total_rows = sum(item.total_rows for item in imports)
    return render_template("main/Dashboard.html", imports=imports, successfuls=successfuls, faileds=faileds, total_rows=total_rows)


@main_bp.route("/profile")
@login_required
def profile():
    return render_template("main/profile.html")


@main_bp.route("/profile/upload-image", methods=["POST"])
@login_required
def upload_profile_image():

    image_file = request.files.get("profile_image")

    if not image_file or image_file.filename == "":
        flash("Please select an image.", "error")
        return redirect(url_for("main.profile"))

    try:
        img = Image.open(image_file)
        img.verify()

        if img.format not in ["JPEG", "PNG", "WEBP"]:
            flash("Only JPG, PNG and WEBP images are allowed.", "error")
            return redirect(url_for("main.profile"))

        image_file.seek(0)
        image_data = image_file.read(2 * 1024 * 1024 + 1)

        if len(image_data) > 2 * 1024 * 1024:
            flash("Image size must be less than 2 MB.", "error")
            return redirect(url_for("main.profile"))

        current_user.profile_image = image_data
        current_user.profile_image_mimetype = Image.MIME[img.format]

        db.session.commit()

        flash("Profile image updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Invalid image file.", "error")

    return redirect(url_for("main.profile"))


@main_bp.route("/profile/image")
@login_required
def profile_image():

    if not current_user.profile_image:
        return redirect(
            url_for("static", filename="images/Default-Avatar.jpg")
        )

    return Response(
        current_user.profile_image,
        mimetype=current_user.profile_image_mimetype or "image/jpeg"
    )





@main_bp.route("/profile/update",methods=["POST"])
@login_required
def update_profile():
    username=request.form.get("username","").strip()
    display_name=request.form.get("display_name","").strip()

    if not username:
        flash("Username cannot ne empty.","error")
        return redirect(url_for("main.profile"))

    if len(username)>8:
        flash("Username cannot exceed 8 characters.","error")
        return redirect(url_for("main.profile"))

    if len(display_name) > 10:
        flash("Display name cannot exceed 10 character","error")
        return redirect(url_for("main.profile"))

    exiting_user=User.query.filter(
        User.username==username,
        User.id != current_user.id
    ).first()

    if exiting_user:
        flash("This username is already taken","error")
        return redirect(url_for("main.profile"))

    try:
        current_user.username=username
        current_user.display_name=display_name or None

        db.session.commit()

        flash("Profile updated successfully","success")

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Profile update failed")
        flash("Could not update your profile.","error")

    return redirect(url_for("main.profile"))
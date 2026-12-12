from flask import Blueprint,render_template
from flask_login import login_required, current_user
from app.models import Import

main_bp=Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def home():
    imports=Import.query.filter_by(user_id=current_user.id).order_by(Import.created_at.desc()).all()
    successfuls=Import.query.filter_by(user_id=current_user.id, status="completed").all()
    faileds=Import.query.filter_by(user_id=current_user.id,status="failed").all()
    total_rows=sum(item.total_rows for item in imports)
    return render_template("main/Dashboard.html",imports=imports,successfuls=successfuls,faileds=faileds,total_rows=total_rows)
import csv
import io
from flask_login import login_required, current_user
from flask import Blueprint, request, render_template, flash, redirect, url_for
from app.models import Import
from werkzeug.utils import secure_filename
from app.extensions import db
from app.services.file_storage import save_csv
from flask import current_app


csvblueprint = Blueprint("csv", __name__)


@csvblueprint.route("/import", methods=["GET", "POST"])
@login_required
def importcsv():
    if request.method == "POST":
        file = request.files.get("csv_file")
        if not file or file.filename == "":
            flash("please select a CSV file.", "warning")
            return redirect(url_for("csv.importcsv"))
        if not file.filename.lower().endswith(".csv"):
            flash("please upload a csv file.", "warning")
            return redirect(url_for("csv.importcsv"))

        content = file.read()

        if not content:
            flash("The uploaded file is empty", "warning")
            return redirect(url_for("csv.importcsv"))

        file.seek(0)

        text_file = io.TextIOWrapper(file, encoding="utf-8-sig", newline="")
        reader = csv.reader(text_file)

        header = next(reader, None)

        if not header:
            flash("CSV file is empty or has no header", "error")
            return redirect(url_for("csv.importcsv"))

        header = [column.strip().lower() for column in header]

        required_columns = ["name", "age", "email"]
        missing_columns = []

        for column in required_columns:
            if column not in header:
                missing_columns.append(column)

        if missing_columns:
            flash(f"Missing columns: {', '.join(missing_columns)}", "error")
            return redirect(url_for("csv.importcsv"))


        total_rows=sum(
            1 for row in reader
            if any(cell.strip() for cell in row)
        )

        new_import=Import(
            filename=secure_filename(file.filename),
            status="pending",
            total_rows=total_rows,
            successful_rows=0,
            failed_rows=0,
            user_id=current_user.id
        )

        db.session.add(new_import)
        db.session.commit()

        flash("CSV uploaded and saved successfully", "success")
        return redirect(url_for("main.home"))

    return render_template("main/import.html")

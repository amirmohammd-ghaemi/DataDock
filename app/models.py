from datetime import datetime, timezone
from flask_login import UserMixin
from app.extensions import db

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password=db.Column(db.String(255), nullable=False)
    role=db.Column(db.String(20), nullable=False, default="user")
    created_at=db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    imports=db.relationship("Import", backref="owner", lazy=True)



class Import(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    filename=db.Column(db.String(255), nullable=False)
    status=db.Column(db.String(20),default="pending", nullable=False)
    total_rows=db.Column(db.Integer, default=0,nullable=False)
    successful_rows=db.Column(db.Integer, default=0, nullable=False)
    failed_rows=db.Column(db.Integer, default=0, nullable=False)
    created_at=db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    user_id=db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
    storage_path=db.Column(db.String(500), nullable=True)
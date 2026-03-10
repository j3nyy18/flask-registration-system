from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Registration(db.Model):
    __tablename__ = "registration_details"

    registration_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(30))
    last_name = db.Column(db.String(30))
    email = db.Column(db.String(30), unique=True)
    password = db.Column(db.String(256))
    address = db.Column(db.Text)
    hobbies = db.Column(db.String(50))
    gender = db.Column(db.Boolean)
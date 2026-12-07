import uuid
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Uuid

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False)


class Movie(db.Model):
    id = db.Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(100), nullable=False)
    director = db.Column(db.String(100))
    year = db.Column(db.Integer)
    poster = db.Column(db.String(255))

    user_id = db.Column(Uuid(as_uuid=True), db.ForeignKey("user.id"), nullable=False)
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


# ---------------------- USER TABLE ----------------------

class User(db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer,primary_key=True)

    full_name = db.Column(db.String(100),nullable=False)

    email = db.Column(db.String(120),unique=True,nullable=False)

    password = db.Column(db.String(100),nullable=False)

    created_date = db.Column(db.DateTime,default=datetime.now)

    def __repr__(self):

        return f"User - {self.full_name}"


# ---------------------- BOOK TABLE ----------------------

class Book(db.Model):

    __tablename__ = "books"

    id = db.Column(db.Integer,primary_key=True)

    title = db.Column(db.String(150),nullable=False)

    author = db.Column(db.String(100),nullable=False)

    isbn = db.Column(db.String(30),unique=True,nullable=False)

    category = db.Column(db.String(100),nullable=False)

    publisher = db.Column(db.String(100),nullable=False)

    publication_year = db.Column(db.Integer,nullable=True)

    price = db.Column(db.Float,nullable=True)

    quantity = db.Column(db.Integer,nullable=True)

    status = db.Column(db.String(30),default="Available")

    cover_image = db.Column(db.String(255),nullable=True)

    description = db.Column(db.Text,nullable=True)

    created_date = db.Column(db.DateTime,default=datetime.now)

    last_updated = db.Column(db.DateTime,default=datetime.now,onupdate=datetime.now)

    def __repr__(self):

        return f"Book - {self.title}"
from flask import Flask
from models import db
from flask_mail import Mail
import os

mail = Mail()


def create_app():
    app = Flask(__name__,static_folder="static",static_url_path="/static")
    app.secret_key = "library123"

    # ---------------- DATABASE ----------------

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///library.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ---------------- UPLOAD FOLDER ----------------

    app.config["UPLOAD_BOOK"] = os.path.join(app.root_path,"static", "uploads", "books")
    os.makedirs(app.config["UPLOAD_BOOK"],exist_ok=True)

    # ---------------- FLASK MAIL ----------------

    app.config["MAIL_SERVER"] = "smtp.gmail.com"
    app.config["MAIL_PORT"] = 587
    app.config["MAIL_USE_TLS"] = True
    app.config["MAIL_USE_SSL"] = False

    # Replace these with your Gmail App Password

    app.config["MAIL_USERNAME"] = "ekamekam449@gmail.com"
    app.config["MAIL_PASSWORD"] = "rprs yflj dyev ziux"
    app.config["MAIL_DEFAULT_SENDER"] = "ekamekam449@gmail.com"

    # ---------------- INITIALIZE ----------------

    db.init_app(app)
    mail.init_app(app)
    with app.app_context():
        db.create_all()
    return app
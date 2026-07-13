from flask import render_template, request, redirect, session, url_for, flash
from werkzeug.utils import secure_filename
from flask_mail import Message
import os


from models import *
from __init__ import create_app, mail

app = create_app()

# ---------------- IMAGE VALIDATION ----------------

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}


def allowed_file(filename):
    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_EXTENSIONS

# ---------------- HOME ----------------

@app.route("/")
def index():
    return redirect(url_for("login"))


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        form_full_name = request.form.get("full_name")
        form_email = request.form.get("email")
        form_password = request.form.get("password")
        form_confirm_password = request.form.get("confirm_password")

        if form_password != form_confirm_password:
            flash("Passwords do not match")
            return redirect(url_for("register"))

        current_user = User.query.filter_by(email=form_email).first()

        if current_user:

            flash("Email already exists")

            return redirect(url_for("register"))

        new_user = User(

            full_name=form_full_name,
            email=form_email,
            password=form_password

        )

        db.session.add(new_user)
        db.session.commit()

        flash("Registration Successful")

        return redirect(url_for("login"))

    else:

        return render_template("register.html")

# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        form_email = request.form.get("email")
        form_password = request.form.get("password")

        current_user = User.query.filter_by(email=form_email).first()

        if current_user and current_user.password == form_password:

            session["user_id"] = current_user.id
            session["user_name"] = current_user.full_name
            session["user_email"] = current_user.email

            flash("Login Successful")

            return redirect(url_for("dashboard"))

        flash("Invalid Email or Password")

        return redirect(url_for("login"))

    else:

        return render_template("login.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        flash("Please Login First")
        return redirect(url_for("login"))
    
    total_books = Book.query.count()
    available_books = Book.query.filter_by(status="Available").count()
    issued_books = Book.query.filter_by(status="Issued").count()
    recent_books = Book.query.order_by(Book.created_date.desc()).limit(5).all()
    return render_template("dashboard.html",total_books=total_books,
        available_books=available_books,issued_books=issued_books,recent_books=recent_books)

# ---------------- ADD BOOK ----------------

@app.route("/add-book", methods=["GET", "POST"])
def add_book():

    if "user_id" not in session:

        flash("Please Login First")

        return redirect(url_for("login"))

    if request.method == "POST":

        form_title = request.form.get("title")
        form_author = request.form.get("author")
        form_isbn = request.form.get("isbn")
        form_category = request.form.get("category")
        form_publisher = request.form.get("publisher")
        form_publication_year = request.form.get("publication_year")
        form_price = request.form.get("price")
        form_quantity = request.form.get("quantity")
        form_status = request.form.get("status")
        form_description = request.form.get("description")

        current_book = Book.query.filter_by(isbn=form_isbn).first()

        if current_book:

            flash("ISBN already exists")

            return redirect(url_for("add_book"))

        form_cover = request.files.get("cover_image")
        filename = None
        if form_cover and form_cover.filename != "":
            if allowed_file(form_cover.filename):
                filename = secure_filename(form_cover.filename)
                path = os.path.join(app.config["UPLOAD_BOOK"],filename)
                form_cover.save(path)
            else:
                flash("Only PNG, JPG, JPEG and GIF images are allowed")
                return redirect(url_for("add_book"))

        publication_year = None
        price = None
        quantity = None

        if form_publication_year != "":
            publication_year = int(form_publication_year)

        if form_price != "":
            price = float(form_price)

        if form_quantity != "":
            quantity = int(form_quantity)

        new_book = Book(

            title=form_title,
            author=form_author,
            isbn=form_isbn,
            category=form_category,
            publisher=form_publisher,
            publication_year=publication_year,
            price=price,
            quantity=quantity,
            status=form_status,
            cover_image=filename,
            description=form_description

        )

        db.session.add(new_book)
        db.session.commit()

        try:

            msg = Message(subject="New Book Added",recipients=[session["user_email"]])
            msg.body = f"""
Hello {session['user_name']},
A new book has been added successfully.

Book Title : {form_title}
Author     : {form_author}
Category   : {form_category}
Quantity   : {quantity}
Status     : {form_status}

Thank You
Library Management System
"""
            mail.send(msg)
        except Exception as e:
            print(e)
        flash("Book Added Successfully")
        return redirect(url_for("books"))
    else:
        return render_template("add_book.html")

# ---------------- VIEW BOOKS ----------------

@app.route("/books")
def books():

    if "user_id" not in session:

        flash("Please Login First")

        return redirect(url_for("login"))

    page = request.args.get("page", 1, type=int)

    books = Book.query.order_by(Book.created_date.desc()).paginate(page=page,per_page=5,error_out=False)

    return render_template("books.html",books=books)


# ---------------- SEARCH BOOK ----------------

@app.route("/search-book", methods=["GET"])
def search_book():

    if "user_id" not in session:

        flash("Please Login First")

        return redirect(url_for("login"))

    search = request.args.get("search", "")

    page = request.args.get("page", 1, type=int)

    if search:

        books = Book.query.filter(

            (Book.title.ilike(f"%{search}%")) |

            (Book.author.ilike(f"%{search}%")) |

            (Book.isbn.ilike(f"%{search}%")) |

            (Book.category.ilike(f"%{search}%")) |

            (Book.status.ilike(f"%{search}%"))).order_by(Book.created_date.desc()).paginate(page=page,per_page=5,error_out=False)

    else:
        books = Book.query.order_by(Book.created_date.desc()).paginate(page=page,per_page=5,error_out=False)
    return render_template("search_book.html",books=books,search=search)

# ---------------- EDIT BOOK ----------------

@app.route("/edit-book/<int:id>", methods=["GET", "POST"])
def edit_book(id):

    if "user_id" not in session:
        flash("Please Login First")
        return redirect(url_for("login"))
    book = Book.query.get_or_404(id)

    if request.method == "POST":

        form_title = request.form.get("title")
        form_author = request.form.get("author")
        form_isbn = request.form.get("isbn")
        form_category = request.form.get("category")
        form_publisher = request.form.get("publisher")
        form_publication_year = request.form.get("publication_year")
        form_price = request.form.get("price")
        form_quantity = request.form.get("quantity")
        form_status = request.form.get("status")
        form_description = request.form.get("description")

        duplicate_book = Book.query.filter(Book.isbn == form_isbn,Book.id != id).first()

        if duplicate_book:
            flash("ISBN already exists")
            return redirect(url_for("edit_book", id=id))
        book.title = form_title
        book.author = form_author
        book.isbn = form_isbn
        book.category = form_category
        book.publisher = form_publisher

        if form_publication_year != "":
            book.publication_year = int(form_publication_year)
        else:
            book.publication_year = None

        if form_price != "":
            book.price = float(form_price)
        else:
            book.price = None

        if form_quantity != "":
            book.quantity = int(form_quantity)
        else:
            book.quantity = None

        book.status = form_status
        book.description = form_description

        form_cover = request.files.get("cover_image")

        if form_cover and form_cover.filename != "":

            if allowed_file(form_cover.filename):

                if book.cover_image:

                    old_image = os.path.join(app.config["UPLOAD_BOOK"],book.cover_image)

                    if os.path.exists(old_image):
                        os.remove(old_image)

                filename = secure_filename(form_cover.filename)

                path = os.path.join(app.config["UPLOAD_BOOK"],filename)
                form_cover.save(path)
                book.cover_image = filename

            else:
                flash("Only PNG, JPG, JPEG and GIF images are allowed")
                return redirect(url_for("edit_book", id=id))
        db.session.commit()
        flash("Book Updated Successfully")
        return redirect(url_for("books"))

    else:
        return render_template("edit_book.html",book=book)

# ---------------- DELETE BOOK ----------------

@app.route("/delete-book/<int:id>")
def delete_book(id):

    if "user_id" not in session:

        flash("Please Login First")

        return redirect(url_for("login"))

    book = Book.query.get(id)

    if book:

        if book.cover_image:
            image_path = os.path.join(app.config["UPLOAD_BOOK"],book.cover_image)

            if os.path.exists(image_path):

                os.remove(image_path)

        db.session.delete(book)
        db.session.commit()

        flash("Book Deleted Successfully")

    else:

        flash("Book Not Found")

    return redirect(url_for("books"))


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    flash("Logged Out Successfully")

    return redirect(url_for("login"))

# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app.run(debug=True,use_reloader=True)    
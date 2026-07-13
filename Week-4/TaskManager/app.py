from flask import Flask, request, render_template, redirect, url_for

app = Flask(__name__)

users = {}
tasks = {}
currentuser = ""

# --------------------------------------LOGIN-------------------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    global currentuser

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username in users and users[username]["password"] == password:
            currentuser = username
            return redirect(url_for("home"))
        else:
            return "Invalid Username or Password"

    return render_template("login.html")


# ----------------------------------REGISTER--------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["full_name"]
        email = request.form["email"]
        username = request.form["user_name"]
        password = request.form["password"]
        confirm = request.form["confirm_pswd"]

        if password != confirm:
            return "Passwords do not match"

        if username in users:
            return "Username already exists"

        users[username] = {
            "fullname": fullname,
            "email": email,
            "password": password
        }

        tasks[username] = []

        return redirect(url_for("login"))

    return render_template("register.html")


# ---------------------------------------HOME---------------------------------
@app.route("/home", methods=["GET", "POST"])
def home():
    global currentuser

    if currentuser == "":
        return redirect(url_for("login"))

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]

        if title and description:
            tasks[currentuser].append({
                "title": title,
                "description": description
            })

    return render_template(
        "home.html",
        name=currentuser,
        tasklist=tasks[currentuser]
    )


# ---------------------------------UPDATE PASSWORD---------------------------------
@app.route("/update", methods=["GET", "POST"])
def update():
    global currentuser

    if currentuser == "":
        return redirect(url_for("login"))

    if request.method == "POST":

        old = request.form["old"]
        new = request.form["new"]
        confirm = request.form["confirm"]

        if users[currentuser]["password"] != old:
            return "Old Password is incorrect"

        if new != confirm:
            return "New Passwords do not match"

        users[currentuser]["password"] = new

        return redirect(url_for("home"))

    return render_template("update_password.html")


# ---------------------------------DELETE ACCOUNT---------------------------------
@app.route("/delete", methods=["GET", "POST"])
def delete():
    global currentuser

    if currentuser == "":
        return redirect(url_for("login"))

    if request.method == "POST":

        users.pop(currentuser, None)
        tasks.pop(currentuser, None)

        currentuser = ""

        return redirect(url_for("login"))

    return render_template("delete_account.html")


# ---------------------------------LOGOUT---------------------------------
@app.route("/logout")
def logout():
    global currentuser

    currentuser = ""

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)



# from flask import Flask, request ,render_template, redirect, url_for
# app = Flask(__name__)

# users = {}
# currentuser=""

# #--------------------------------------LOGIN-------------------------------------
# @app.route("/", methods=["GET", "POST"])
# def login():
#     global currentuser
#     if request.method == "POST":
#         username = request.form["username"]
#         password = request.form["password"]
#         if username in users and users[username]["password"]==password:
#             currentuser = username
#             return redirect(url_for("home"))
#         else:
#             return "Invalid Username and Password"
    
#     return render_template("login.html")

# #----------------------------------REGISTER--------------------------------------
# @app.route("/register", methods=["GET", "POST"])
# def register():

#     if request.method == "POST":

#         fullname = request.form["full_name"]
#         email = request.form["email"]
#         username = request.form["user_name"]
#         password = request.form["password"]
#         confirm = request.form["confirm_pswd"]
#         if password == confirm:
#             if username in users:
#                 return "Already Registered"
#             else:
#                 users[username] = {
#                     "fullname": fullname,
#                     "email": email,
#                     "password": password
#             }
#         else:
#             return "Incorrect Passwords"
#         return redirect(url_for("login"))

#     return render_template("register.html")

# #---------------------------------------HOME---------------------------------
# @app.route("/home" , methods=["GET", "POST"])
# def home():
#     return render_template("home.html",name=currentuser)


# # ---------------------------------UPDATE PASSWORD---------------------------------
# @app.route("/update", methods=["GET", "POST"])
# def update():
#     global currentuser

#     if request.method == "POST":
#         old = request.form["old"]
#         new = request.form["new"]
#         confirm = request.form["confirm"]

#         if users[currentuser]["password"] == old:

#             if new == confirm:

#                 users[currentuser]["password"] = new
#                 return redirect(url_for("home"))

#             else:
#                 return "New Password does not match"

#         else:
#             return "Old Password is incorrect"

#     return render_template("update_password.html")

# # ---------------------------------DELETE ACCOUNT---------------------------------
# @app.route("/delete", methods=["GET", "POST"])
# def delete():
#     global currentuser
#     if request.method=="POST":
#         users.pop(currentuser)
#         currentuser=None
#         return redirect(url_for("login"))
#     return render_template("delete_account.html")

# #---------------------------------LOGOUT---------------------------------
# @app.route("/logout")
# def logout():
#     global currentuser
#     currentuser = None
#     return redirect(url_for("login"))

# if __name__=="__main__": 
#     app.run(debug=True,use_reloader=True)
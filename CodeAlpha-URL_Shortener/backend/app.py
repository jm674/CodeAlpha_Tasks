from flask import Flask, request, jsonify, redirect, render_template, url_for
from flask_pymongo import PyMongo
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import string, random
from bson import ObjectId

app = Flask(__name__)
app.secret_key = "supersecretkey"

# MongoDB
app.config["MONGO_URI"] = "mongodb://localhost:27017/urlshortener"
mongo = PyMongo(app)

# Login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"  # redirect to login page automatically

# User model
class User(UserMixin):
    def __init__(self, user):
        self.id = str(user["_id"])
        self.username = user.get("username")

@login_manager.user_loader
def load_user(user_id):
    user = mongo.db.users.find_one({"_id": ObjectId(user_id)})
    return User(user) if user else None

@app.route("/")
def welcome():
    return render_template("home.html")

# Home route
@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# Dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    urls = list(mongo.db.urls.find({"user_id": current_user.id}))
    return render_template("dashboard.html", username=current_user.username, urls=urls)

# Register page
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if mongo.db.users.find_one({"username": username}):
            return "User already exists", 400

        hashed_password = generate_password_hash(password)
        mongo.db.users.insert_one({
            "username": username,
            "password": hashed_password
        })
        return redirect(url_for("login"))

    return render_template("register.html")

# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user_data = mongo.db.users.find_one({"username": username})
        if user_data and check_password_hash(user_data["password"], password):
            login_user(User(user_data))
            return redirect(url_for("dashboard"))
        return "Invalid credentials", 401

    return render_template("login.html")

# Logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# Shorten URL
@app.route("/shorten", methods=["POST"])
@login_required
def shorten():
    original_url = request.form["url"]
    short_code = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    mongo.db.urls.insert_one({
        "user_id": current_user.id,
        "original_url": original_url,
        "short_code": short_code,
        "clicks": 0
    })
    return redirect(url_for("dashboard"))

# Redirect short URL
@app.route("/<code>")
def redirect_url(code):
    url = mongo.db.urls.find_one({"short_code": code})
    if not url:
        return "Short URL not found", 404

    mongo.db.urls.update_one({"_id": url["_id"]}, {"$inc": {"clicks": 1}})
    return redirect(url["original_url"])


@app.route("/delete/<short_code>", methods=["POST"])
@login_required
def delete_url(short_code):
    mongo.db.urls.delete_one({
        "short_code": short_code,
        "user_id": current_user.id
    })
    return redirect(url_for("dashboard"))

    
    

if __name__ == "__main__":
    app.run(debug=True)

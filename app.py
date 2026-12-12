from flask import Flask, render_template, request

from app_core.auth import log_user_in, login_required
from app_core.db import init_app
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
init_app(app)

@app.route("/")
@login_required
def index():
    return render_template("base.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        log_user_in(username, password)
    return render_template("login.html")
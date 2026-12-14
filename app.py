from flask import Flask, redirect, render_template, request, session, url_for

from app_core.auth import log_user_in, log_user_out, login_required, role_required
from app_core.db import init_app
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
init_app(app)


@app.route("/operator")
@login_required
@role_required("operator")
def operator():
    return render_template("base.html", role=session["user_role"])


@app.route("/admin")
@login_required
@role_required("admin")
def admin():
    return render_template("base.html", role=session["user_role"])


@app.route("/master")
@login_required
@role_required("master")
def master():
    return render_template("base.html", role=session["user_role"])


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        log_user_in(email, password)
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    log_user_out()
    return redirect(url_for("login"))
from sqlite3 import Error, IntegrityError, OperationalError

import click
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash

from app_core.auth import (
    log_user_in,
    log_user_out,
    login_required,
    registred_email,
    role_required,
)
from app_core.db import get_db, init_app
from config import Config

# init application and db and sets all env configs
app = Flask(__name__)
app.config.from_object(Config)
init_app(app)


# set a command in the application to insert a first master user if not exists yet
# you can run "flask register-master" in the terminar to starts this command
# or you can use "flask register-master <your-passwrod>" to custom the pass
# default email is "master@master.com" and password is "1234@Pass"
@app.cli.command("register-master")
@click.argument("password", required=False, default="1234@Pass")
def register_master_user(password):
    name = "master"
    email = "master@master.com"
    role = "master"

    if registred_email(email):
        click.echo(f"Master already exists! email: {email}")
        return

    db = get_db()
    try:
        db.execute("INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)", (name, email, generate_password_hash(password), role))
    except IntegrityError as e:
        db.rollback()
        click.echo(f"Error: {e}")
        return
    except OperationalError as e:
        db.rollback()
        click.echo(f"Error: {e}")
        return
    except Error as e:
        db.rollback()
        click.echo(f"Error: {e}")
        return
    db.commit()
    click.echo(f"Master added successfully! email: master@master.com | password: {password}")
    return


# ------------------------------------------------------- Index ------------------------------------------------------- #
@app.route("/")
@login_required
def index():
    return redirect(url_for(session['user_role']))
    

# ------------------------------------------------------ Operator ----------------------------------------------------- #
@app.route("/operator")
@login_required
@role_required("operator")
def operator():
    return render_template("base.html", role=session["user_role"])


# ------------------------------------------------------- Admin ------------------------------------------------------- #
@app.route("/admin")
@login_required
@role_required("admin")
def admin():
    return render_template("base.html", role=session["user_role"])


# ------------------------------------------------------- Master ------------------------------------------------------ #
@app.route("/master")
@login_required
@role_required("master")
def master():
    return render_template("base.html", role=session["user_role"])


# ---------------------------------------------------- Login/Logout --------------------------------------------------- #
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        return log_user_in(email, password)
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    log_user_out()
    return redirect(url_for("login"))
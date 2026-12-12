from functools import wraps

from flask import flash, redirect, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash  # noqa: F401

from app_core.db import get_db


def auth_user_id(user_id) -> bool:
    try:
        user_id = int(user_id)
    except ValueError:
        return False

    db = get_db()
    user = db.execute("SELECT id FROM users WHERE id = ? AND is_active = 1", (user_id,)).fetchone()
    if not user:  # noqa: SIM103
        return False
    return True


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id or not auth_user_id(user_id):
            session.clear()
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def auth_username(username) -> bool:
    try:
        username = str(username)
    except ValueError:
        return False

    db = get_db()
    user = db.execute("SELECT name FROM users WHERE id = ? AND is_active = 1", (username,)).fetchone()
    if not user or user["name"] != username: # noqa: SIM103
        return False
    return True


def auth_pass(password) -> bool:
    try:
        password = str(password)
    except ValueError:
        return False

    db = get_db()
    pw_hash = db.execute("SELECT password_hash FROM users WHERE id = ? AND is_active = 1", (password,)).fetchone()

    try:
        return check_password_hash(pwhash=pw_hash, password=password)
    except AttributeError:
        return False

def log_user_in(username, password) -> None:
    try:
        username = str(username)
        password = str(password)
    except ValueError:
        flash("invalid username or password", "error")
        return redirect(url_for("login"))

    if not auth_pass(password) or not auth_username(username):
        flash("invalid username or password", "error")
        return redirect(url_for("login"))
    db = get_db()
    user_id = db.execute("SELECT id FROM users WHERE name = ? AND is_active = 1", (username,)).fetchone()

    if not user_id:
        flash("invalid username or password", "error")
        return redirect(url_for("login"))
    session["user_id"] = user_id["id"]
    return redirect(url_for("index"))
from functools import wraps

from flask import abort, flash, redirect, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash  # noqa: F401

from app_core.db import get_db


def auth_user_id(user_id: int) -> bool:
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


def role_required(role: str):
    def role_decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_role = session.get("user_role")
            if not user_role or user_role != role:
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return role_decorator


def check_email(email: str) -> bool:
    db = get_db()
    user = db.execute("SELECT email FROM users WHERE id = ? AND is_active = 1", (email,)).fetchone()
    if not user or user["email"] != email or not "TODO": # TODO: use email_validator lib with validate_email
        return False
    return True


def auth_pass(password: str) -> bool:
    db = get_db()
    pw_hash = db.execute("SELECT password_hash FROM users WHERE id = ? AND is_active = 1", (password,)).fetchone()

    try:
        return check_password_hash(pwhash=pw_hash, password=password)
    except AttributeError:
        return False

def log_user_in(email: str, password: str) -> redirect:
    try:
        email = str(email)
        password = str(password)
    except ValueError:
        flash("invalid email or password", "error")
        return redirect(url_for("login"))

    if not auth_pass(password) or not check_email(email):
        flash("invalid email or password", "error")
        return redirect(url_for("login"))
    db = get_db()
    user = db.execute("SELECT id, role FROM users WHERE email = ? AND is_active = 1", (email,)).fetchone()

    if not user:
        flash("invalid email or password", "error")
        return redirect(url_for("login"))
    
    session["user_id"] = user["id"]
    session["user_role"] = user["role"]

    match session["role"]:
        case "operator":
            return redirect(url_for("operator"))
        case "admin":
            return redirect(url_for("admin"))
        case "master":
            return redirect(url_for("master"))


def log_user_out():
    session.clear()


def log_on_user(name: str, email: str, password: str, role: str):
    if not check_email(email):
        return # TODO
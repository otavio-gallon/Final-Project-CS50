"""Authentication, authorization, and user registration helpers."""

import re
from functools import wraps
from sqlite3 import Error, IntegrityError, OperationalError

from email_validator import EmailNotValidError, validate_email
from flask import Response, abort, flash, redirect, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app_core.db import get_db
from app_core.utils import flash_data_and_error


def auth_user_id(user_id: int) -> bool:
    """Return whether a user ID belongs to an active account."""
    # FIXME: isinstance verification for session/user ID values
    db = get_db()
    user = db.execute("SELECT id FROM users WHERE id = ? AND is_active = 1", (user_id,)).fetchone()
    return bool(user)


def login_required(f):
    """Redirect unauthenticated or inactive users to the login page."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id or not auth_user_id(user_id):
            flash("login first", "error")
            session.clear()
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def role_required(role: str):
    """Restrict a route to users with the required session role."""
    def role_decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_role = session.get("user_role")
            if not user_role or user_role != role:
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return role_decorator


def registred_email(email: str) -> bool:
    """Return whether an active account uses the provided email."""
    # FIXME: isinstance verification for email input
    db = get_db()
    user = db.execute("SELECT email FROM users WHERE email = ? AND is_active = 1", (email,)).fetchone()
    return bool(user)


def auth_email(email: str) -> tuple[bool, list[str]]:
    """Validate and normalize an email, then check that it is registered."""
    # FIXME: isinstance verification for email input before normalization
    errors = []
    try:
        email = validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError:
        errors.append("invalid email: not exist")
        return False, errors
    
    if not registred_email(email):
        errors.append("invalid email: not registred")
        return False, errors
    return True, [email]


def get_password_hash(email: str) -> str | None:
    """Retrieve the password hash for an active account."""
    # FIXME: isinstance verification for email input
    db = get_db()
    pw_hash = db.execute("SELECT password_hash FROM users WHERE email = ? AND is_active = 1", (email,)).fetchone()

    if pw_hash is None:
        return None
    return pw_hash["password_hash"]


def auth_pass(password: str, email: str) -> tuple[bool, str | None]:    
    """Verify a password against the stored hash."""
    # FIXME: isinstance verification for password and email inputs
    pw_hash = get_password_hash(email)
    if pw_hash is None:
        return False, "Invalid email: email not registred"
    
    if check_password_hash(pwhash=pw_hash, password=password) is True:
        return True, None
    return False, "Invalid password: password not match"


def validate_password_strenght(password: str) -> tuple[bool, list[str]]:
    """Check the password against the application's strength requirements."""
    # FIXME: isinstance verification for password input before length and regex checks
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
        return False, errors
    elif not re.search(r"[A-Z]", password):
        errors.append("Password must include at least one uppercase letter.")
        return False, errors
    elif not re.search(r"[a-z]", password):
        errors.append("Password must include at least one lowercase letter.")
        return False, errors
    elif not re.search(r"\d", password):
        errors.append("Password must include at least one number.")
        return False, errors
    elif not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        errors.append("Password must include at least one special character.")
        return False, errors
    elif re.search(r"\s", password):
        errors.append("Password cannot contain spaces.")
        return False, errors

    return True, []


def log_user_in(email: str, password: str) -> Response:
    """Authenticate a user, update the session, and redirect by role."""
    # FIXME: isinstance verification for email and password before lower(), lookup, or hashing checks
    email = email.lower()
    if not registred_email(email) or not auth_pass(password, email)[0]:
        flash("invalid email or password", "error")
        return redirect(url_for("login"))
    db = get_db()
    user = db.execute("SELECT id, role FROM users WHERE email = ? AND is_active = 1", (email,)).fetchone()
    
    session["user_id"] = user["id"]
    session["user_role"] = user["role"]

    match session["user_role"]:
        case "operator":
            return redirect(url_for("operator"))
        case "admin":
            return redirect(url_for("admin"))
        case "master":
            return redirect(url_for("master"))


def log_user_out():
    """Clear all session data for the current user."""
    session.clear()


def resgister_user(name: str, email: str, password: str, role: str):
    """Validate and insert a new user, preserving form values on failure."""
    # FIXME: isinstance verification for name, email, password, and role form inputs
    form_data = locals().copy()
    try:
        email = validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError:
        flash_data_and_error("Invalid email: email not exist", form_data)
        return redirect(url_for("register_user"))

    if registred_email(email):
        flash_data_and_error("Invalid email: email already registred", form_data)
        return redirect(url_for("register_user"))

    auth_response, strlist_response = validate_password_strenght(password)
    if not auth_response:
        flash_data_and_error(strlist_response[0], form_data)
        return redirect(url_for("register_user"))

    db = get_db()
    try:
        db.execute("INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)", (name, email, generate_password_hash(password), role))
    except IntegrityError:
        db.rollback()
        flash_data_and_error("Could not register user: email already exists or invalid data.", form_data)
        return redirect(url_for("register_user"))
    except OperationalError:
        db.rollback()
        flash_data_and_error("Temporary database error while saving user. Please try again.", form_data)
        return redirect(url_for("register_user"))
    except Error:
        db.rollback()
        flash_data_and_error("Unexpected database error while registering user.", form_data)
        return redirect(url_for("register_user"))

    db.commit()
    flash("user added successfully", "success_popup")
    return redirect(url_for("register_user"))
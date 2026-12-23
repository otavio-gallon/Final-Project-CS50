"""Authentication, authorization, and user registration helpers."""

import re
from functools import wraps

from email_validator import EmailNotValidError, validate_email
from flask import Response, abort, flash, redirect, session, url_for
from werkzeug.security import check_password_hash

from app_core.db import get_db


def auth_user_id(user_id: int) -> bool:
    """Return whether a user ID belongs to an active account."""
    # User IDs must be integers before they are used in the database query.
    if not isinstance(user_id, int):
        return False
    # Only active accounts are accepted for authentication.
    db = get_db()
    user = db.execute("SELECT id FROM users WHERE id = ? AND is_active = 1", (user_id,)).fetchone()
    return bool(user)


def login_required(f):
    """Redirect unauthenticated or inactive users to the login page."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Read the user ID from the session and verify that the account is active.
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
            # Compare the session role with the role required by the route.
            user_role = session.get("user_role")
            if not user_role or user_role != role:
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return role_decorator


def registred_email(email: str) -> bool:
    """Return whether an active account uses the provided email."""
    if not isinstance(email, str):
        return False
    db = get_db()
    user = db.execute("SELECT email FROM users WHERE email = ? AND is_active = 1", (email,)).fetchone()
    return bool(user)


def auth_email(email: str) -> tuple[bool, list[str]]:
    """Validate and normalize an email, then check that it is registered."""
    # Accumulate validation messages in a list so the caller can display them.
    errors = []
 
    if not isinstance(email, str):
        errors.append("invalid email: type error")
        return False, errors
 
    try:
        # Normalize the address without performing external deliverability checks.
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
    if not isinstance(email, str):
        return None
    db = get_db()
    pw_hash = db.execute("SELECT password_hash FROM users WHERE email = ? AND is_active = 1", (email.lower(),)).fetchone()

    if pw_hash is None:
        return None
    return pw_hash["password_hash"]


def auth_pass(password: str, email: str) -> tuple[bool, str | None]:    
    """Verify a password against the stored hash."""
    # Both values must be strings before password verification begins.
    if not isinstance(password, str) or not isinstance(email, str):
        return False, "Invalid email/Password: type error"
    pw_hash = get_password_hash(email)
    if pw_hash is None:
        return False, "Invalid email: email not registred"
    
    if check_password_hash(pwhash=pw_hash, password=password) is True:
        return True, None
    return False, "Invalid password: wrong password"


def validate_password_strenght(password: str) -> tuple[bool, list[str]]:
    """Check the password against the application's strength requirements."""
    # Collect the first applicable strength error for the caller.
    error = []

    if not isinstance(password, str):
        error.append("Invalid Password: Type Error")
        return False, error
    elif len(password) < 8:
        error.append("Password must be at least 8 characters long")
        return False, error
    elif not re.search(r"[A-Z]", password):
        error.append("Password must include at least one uppercase letter.")
        return False, error
    elif not re.search(r"[a-z]", password):
        error.append("Password must include at least one lowercase letter.")
        return False, error
    elif not re.search(r"\d", password):
        error.append("Password must include at least one number.")
        return False, error
    elif not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        error.append("Password must include at least one special character.")
        return False, error
    elif re.search(r"\s", password):
        error.append("Password cannot contain spaces.")
        return False, error

    return True, []


def log_user_in(email: str, password: str) -> Response:
    """Authenticate a user, update the session, and redirect by role."""
    # Reject non-string credentials before applying session or database logic.
    if not isinstance(email, str) or not isinstance(password, str):
        return redirect(url_for("login"))
    
    email = email.lower()
    # Verify that the account exists and that the password matches.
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
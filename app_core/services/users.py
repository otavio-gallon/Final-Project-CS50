from sqlite3 import Error, IntegrityError, OperationalError

from email_validator import EmailNotValidError, validate_email
from flask import abort, flash, redirect, session, url_for
from werkzeug.security import generate_password_hash

from app_core.auth import registred_email, validate_password_strenght
from app_core.db import get_db
from app_core.utils import flash_data_and_error


def new_user(name: str, email: str, password: str, role: str):
    """Validate and insert a new user, preserving form values on failure."""
    # Only master users may register other users.
    user_role = session.get("user_role")
    if user_role != "master":
        return abort(401)

    # Copy the form values so they can be restored after a validation error.
    form_data = locals().copy()

    # Ensure every submitted field uses the expected string type.
    for key, value in form_data:
        if not isinstance(value, str):
            flash_data_and_error(f"Invalid {key}: type error")
            return redirect(url_for("register_user"))

    try:
        # Normalize and validate the email address.
        email = validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError:
        flash_data_and_error("Invalid email: email not exist", form_data)
        return redirect(url_for("register_user"))

    if registred_email(email):
        flash_data_and_error("Invalid email: email already registred", form_data)
        return redirect(url_for("register_user"))

    auth_response, strlist_response = validate_password_strenght(password)
    # Stop registration if the password does not meet the strength requirements.
    if not auth_response:
        flash_data_and_error(strlist_response[0], form_data)
        return redirect(url_for("register_user"))

    db = get_db()
    try:
        # Hash the password and insert the new user record.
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
    flash("User added successfully", "success_popup")
    return redirect(url_for("register_user"))
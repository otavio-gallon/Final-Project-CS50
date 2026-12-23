"""Database operations for brands and machinery records."""

from sqlite3 import Error, IntegrityError, OperationalError

from flask import abort, current_app, flash, redirect, session, url_for

from app_core.db import get_db
from app_core.timezone import today_str_br, verify_date_str
from app_core.utils import flash_data_and_error


def new_brand(brand_name: str):
    """Insert a new machinery brand after validating the request."""
    # Reject values that do not match the expected string type.
    if not isinstance(brand_name, str):
        flash_data_and_error("Invalid brand name: type error")

    # Only administrators may register machinery brands.
    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    form_data = locals().copy()

    # Open the database before validating and inserting the brand.
    db = get_db()
    try:
        # Insert the brand name; its uniqueness is enforced by the database.
        db.execute("INSERT INTO brands (name) VALUES (?)", (brand_name,))
    except IntegrityError:
        flash_data_and_error(
            f"Could not insert brand: {brand_name} already exist", form_data
        )
        return redirect(url_for("brands"))
    except OperationalError:
        db.rollback()
        flash_data_and_error(
            "Temporary database error while saving brand. Please try again.", form_data
        )
        return redirect(url_for("brands"))
    except Error:
        db.rollback()
        flash_data_and_error(
            "Unexpected database error while inserting brand.", form_data
        )
        return redirect(url_for("brands"))

    db.commit()
    flash("Brand added successfully", "success_popup")
    return redirect(url_for("insert_brand"))


def new_machinery(
    name: str,
    brand_id: int,
    acquisition_date: str,
    interval_days: int = 30,
    default_operator_id: int | None = None,
):
    """Validate and insert a machinery record into the database."""
    # Only administrators may register machinery.
    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    # Preserve the submitted values for cached form fields after an error.
    form_data = locals().copy()

    # Validate all submitted types before querying or writing to the database.
    match form_data:
        case {
            "name": str(),
            "brand_id": int(),
            "acquisition_date": str(),
            "interval_days": int(),
            "default_operator_id": (int() | None) as values
        } if not isinstance(values, bool):
            pass
        case _:
            flash_data_and_error("Invalid Values: type error", form_data)
            return redirect(url_for("insert_machinery"))

    db = get_db()
    # Check whether the selected brand is already registered.
    if not db.execute("SELECT id FROM brands WHERE brand_id = ?", (brand_id,)):
        flash_data_and_error("Invalid brand: brand not registred", form_data)
        return redirect(url_for("insert_machinery"))

    if not verify_date_str(acquisition_date):
        flash_data_and_error("Invalid date: invalid aquisition date", form_data)
        return redirect(url_for("insert_machinery"))

    try:
        # Insert the machinery and calculate its initial due date.
        db.execute(
            "INSERT INTO machinery (name, brand_id, default_operator_id, aquisition_date, interval_days, next_due_date) VALUES (?, ?, ?, ?, ?, ?)",
        (name, brand_id, default_operator_id, acquisition_date, interval_days, today_str_br(current_app.config.get("TIMEZONE_NAME")))
        )
    except IntegrityError as e:
        error = str(e)

        match error:
            case msg if "NOT NULL constraint failed: machinery.name" in msg:
                flash_data_and_error("Invalid name: insert a name for the machinery", form_data)
                return redirect(url_for("insert_machinery"))
            case msg if "FOREIGN KEY constraint failed" in msg:
                flash_data_and_error("Invalid id: insert a valid operator id", form_data)
                return redirect(url_for("insert_machinery"))
            case msg if "NOT NULL constraint failed: machinery.interval_days" in msg or "CHECK constraint failed: chk_interval_positive" in msg:
                flash_data_and_error("Invalid Interval: insert a interval days between 1 and 30", form_data)
                return redirect(url_for("insert_machinery"))
    except Error:
        flash_data_and_error("Unexpected database error while inserting machinery", form_data)
        return redirect(url_for("insert_machinery"))
    except OperationalError:
        flash_data_and_error("Temporary database error while saving machinery. Please try again", form_data)
        return redirect(url_for("insert_machinery"))

    db.commit()
    flash("Machinery added successfully", "success_popup")
    return redirect(url_for("insert_machinery"))
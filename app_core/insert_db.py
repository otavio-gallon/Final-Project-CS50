from sqlite3 import Error, IntegrityError, OperationalError

from flask import abort, flash, redirect, session, url_for

from app_core.db import get_db
from app_core.timezone import verify_date_str
from app_core.utils import flash_data_and_error


def new_brand(brand_name: str):
    if not isinstance(brand_name, str):
        flash_data_and_error("Invalid brand name: type error")

    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    form_data = locals().copy()

    db = get_db()
    try:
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
    flash("brand added successfully", "success_popup")
    return redirect(url_for("insert_brand"))


def new_machinery(
    name: str,
    brand_id: int,
    acquisition_date: str,
    interval_days: int = 30,
    default_operator_id: int | None = None,
):
    form_data = locals().copy()

    match form_data:
        case {
            "name": str(),
            "brand_id": int(),
            "acquisition_date": str(),
            "interval_days": int(),
            "default_operator_id": (int() | None) as values,
        } if not isinstance(values, bool):
            pass
        case _:
            flash_data_and_error("Invalid Values: type error", form_data)
            return redirect(url_for("insert_machinery"))

    db = get_db()
    if not db.execute("SELECT id FROM brands WHERE brand_id = ?", (brand_id,)):
        flash_data_and_error("Invalid brand: brand not registred", form_data)
        return redirect(url_for("insert_machinery"))

    if not verify_date_str(acquisition_date):
        flash_data_and_error("Invalid date: invalid aquisition date")
        return redirect(url_for("insert_machinery"))

    # TODO: calc next_due_date

    try:
        db.execute(
            "INSERT INTO machinery (name, brand_id, default_operator_id, aquisition_date, interval_days, next_due_date)"
        )
        # TODO: finish insertion
    except:
        # TODO: Add exception for IntegrityError, Error and OperationalError
        # TODO: catch IntegrityError strings and send flask message to te user with the especified error
        # use CONSTRAINTs
        return

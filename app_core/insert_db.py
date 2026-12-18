from sqlite3 import Error, IntegrityError, OperationalError

from flask import abort, flash, redirect, session, url_for

from app_core.db import get_db
from app_core.utils import flash_data_and_error


def new_brand(brand_name: str):
    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    form_data = locals().copy()

    db = get_db()
    try:
        db.execute("INSERT INTO brands (name) VALUES (?)", (brand_name,))
    except IntegrityError:
        flash_data_and_error(f"Could not insert brand: {brand_name} already exist", form_data)
        return redirect(url_for("brands"))
    except OperationalError:
        db.rollback()
        flash_data_and_error("Temporary database error while saving brand. Please try again.", form_data)
        return redirect(url_for("brands"))
    except Error:
        db.rollback()
        flash_data_and_error("Unexpected database error while inserting brand.", form_data)
        return redirect(url_for("brands"))

    db.commit()
    flash("brand added successfully", "success_popup")
    return redirect(url_for("brands"))
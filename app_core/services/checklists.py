from sqlite3 import Error, IntegrityError, OperationalError

from flask import abort, flash, redirect, session, url_for

from app_core.db import get_db
from app_core.utils import flash_data_and_error


def new_checklist(machinery_id: int, version: int, title: str):
    """Create a checklist template for a machine and a specific version."""
    # Only administrators may register checklist.
    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    # Capture the submitted values so they can be reused by error messages.
    form_data = locals().copy()
    
    # Validate the submitted types before accessing the database.
    match form_data:
        case {
            "machinery_id": int(),
            "version": int(),
            "title": str() as values
        } if not isinstance(values, bool):
            pass
        case _:
            flash_data_and_error("Invalid Values: type error", form_data)
            return redirect(url_for("insert_checklist"))

    # Open the application database connection.
    db = get_db()

    try:
        # Insert the new checklist template.
        db.execute("INSERT INTO checklist_templates (machinery_id, version, title) VALUES (?, ?, ?)",
        (machinery_id, version, title)
        )
    except IntegrityError as e:
        # Read the database constraint error to determine the cause.
        error = str(e)

        match error:
            case msg if "UNIQUE constraint failed: checklist_templates.machinery_id, checklist_templates.version" in msg:
                flash_data_and_error("Could not insert this checklist: the version for this machine already exists", form_data)
                return redirect(url_for("insert_checklist"))
    except Error:
        flash_data_and_error("Unexpected database error while inserting checklist", form_data)
        return redirect(url_for("insert_checklist"))
    except OperationalError:
        flash_data_and_error("Temporary database error while saving checklist. Please try again", form_data)
        return redirect(url_for("insert_checklist"))

    # Save the insert and notify the user of success.
    db.commit()
    flash("Checklist added successfully", "success_popup")
    return redirect(url_for("insert_checklist"))


def new_checklist_item(checklist_id: int, sort_order: int, prompt: str, input_type: str):
    """Create a checklist item and store its display order and input type."""
    # Only administrators may register checklist item.
    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    # Capture the submitted values so they can be reused by error messages.
    form_data = locals().copy()
    
    # Validate the submitted types before accessing the database.
    match form_data:
            case {
                "checklist_id": int(),
                "sort_order": int(),
                "prompt": str(),
                "input_type": str() as values
            } if not isinstance(values, bool):
                pass
            case _:
                flash_data_and_error("Invalid Values: type error", form_data)
                return redirect(url_for("insert_checklist_items"))

    # Open the application database connection.
    db = get_db()

    try:
        # Insert the checklist item with its display order and expected answer type.
        db.execute("INSERT INTO checklist_items (checklist_id, sort_oreder, prompt, input_type) VALUES (?, ?, ?, ?)",
                   (checklist_id, sort_order, prompt, input_type)
                   )
    except IntegrityError as e:
        # Read the database constraint error to determine the cause.
        error = str(e)

        match error:
            case msg if "CHECK constraint failed: chk_input_type" in msg:
                flash_data_and_error("Invalid input type: type must be \"text\", \"number\" or \"bool\"", form_data)
                return redirect(url_for("insert_checklist_items"))
            case msg if "FOREIGN KEY constraint failed" in msg:
                flash_data_and_error("Invalid checklist: checklist not exist", form_data)
                return redirect(url_for("insert_checklist_items"))

    # Save the insert and notify the user of success.
    db.commit()
    flash("Checklist item added successfully", "success_popup")
    return redirect(url_for("insert_checklist_items"))
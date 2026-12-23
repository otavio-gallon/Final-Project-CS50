"""Reserved module for work-order database operations."""

from sqlite3 import Error, IntegrityError, OperationalError  # noqa: F401
from flask import session, abort, redirect, url_for

import app_core.db  # noqa: F401
from app_core.utils import flash_data_and_error


def new_work_order(
    checklist_id: int,
    operator_id: int,
    opened_at: str,
    due_date: str,
    created_by_id: int | None = None,
):
    # Only administrators may register workorders.
    user_role = session.get("user_role")
    if user_role != "admin":
        return abort(401)

    form_data = locals().copy()

    match form_data:
        case {
            "checklist_id": int(),
            "operator_id": int(),
            "opened_at": str(),
            "due_date": str(),
            "created_by_id": (int() | None) as values,
        } if not isinstance(values, bool):
            pass
        case _:
            flash_data_and_error("Invalid Values: type error", form_data)
            return redirect(url_for("insert_work_order"))

"""Shared helpers for displaying validation and database errors."""

from flask import flash


def flash_data_and_error(message: str, form_data: dict, ignore: tuple = ("password",)):
    """Display an error and restore non-sensitive form fields in the session."""
    # Flash the error message with the application error category.
    flash(message, "error")
    # Cache every non-empty, non-sensitive submitted value for form repopulation.
    for field, value in form_data.items():
        if field not in ignore and value:
            flash(value, f"{field}_cached")
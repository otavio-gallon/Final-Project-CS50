"""Shared helpers for displaying validation and database errors."""

from flask import flash


def flash_data_and_error(message: str, form_data: dict, ignore: tuple = ("password",)):
    """Display an error and restore non-sensitive form fields in the session."""
    flash(message, "error")
    for field, value in form_data.items():
        if field not in ignore and value:
            flash(value, f"{field}_cached")
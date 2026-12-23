"""SQLite database helpers and Flask integration."""

import sqlite3
from pathlib import Path

import click
from flask import Flask, current_app, g


def get_db() -> sqlite3.Connection:
    """Return the SQLite connection for the current application context."""
    # Reuse the database connection for the lifetime of the Flask context.
    if "db" not in g:
        # Resolve the configured path and create its parent directory if needed.
        db_path = Path(current_app.config["DATABASE_PATH"])
        db_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        # Keep the connection in g for reuse during the application context.
        g.db = conn
    return g.db


def close_db(e=None) -> None:
    """Close the current application context's database connection."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Initialize the database using the configured SQL schema."""
    # Read the schema file and execute all SQL statements.
    db = get_db()
    schema_path = Path(current_app.config["SCHEMA_PATH"])
    with open(schema_path, "r", encoding="utf-8") as f:
        db.executescript(f.read())
    db.commit()


@click.command("init-db")
def init_db_command() -> None:
    """Initialize the database through the Flask CLI."""
    init_db()
    click.echo("Database initialized.")


def init_app(app: Flask) -> None:
    """Register database cleanup and the init-db CLI command."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)

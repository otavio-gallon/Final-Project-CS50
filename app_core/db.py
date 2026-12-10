import sqlite3
from pathlib import Path

import click
from flask import Flask, current_app, g


# Open a database connection if one does not already exist;
# otherwise, return the existing connection.
def get_db() -> sqlite3.Connection:
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE_PATH"])
        # Create the db path if not exist
        db_path.parent.mkdir(parents=True, exist_ok=True)

        # Connect with the db
        conn = sqlite3.connect(db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        # save the connection in an object to return it
        g.db = conn
    return g.db


# Close db connection if exist
def close_db(e=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


# read the schema of the db and create it
def init_db() -> None:
    db = get_db()
    schema_path = Path(current_app.config["SCHEMA_PATH"])
    with open(schema_path, "r", encoding="utf-8") as f:
        db.executescript(f.read())
    db.commit()


@click.command("init-db")  # Turn init_db_command in to a commandline "flask init-db"
# Init db from the terminal
def init_db_command() -> None:
    init_db()
    click.echo("Database initialized.")


def init_app(app: Flask) -> None:
    # set close_db to auto load after every db request
    app.teardown_appcontext(close_db)
    # Set the command init-db in the Flask aplication
    app.cli.add_command(init_db_command)

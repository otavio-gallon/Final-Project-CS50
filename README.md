# Final Project CS50
#### Video Demo:  <URL HERE>
#### Description:

This is my final project of the CS50 harvard course.

The initial ideia is a web-based application using JavaScript, Python, and SQL.

## Requirements to Run the Project

- Python 3.9 or higher.
- `pip` to install the dependencies listed in `requirements.txt`.
- SQLite, used through the `sqlite3` library included with Python.
- A terminal configured to execute Python and Flask commands.

It is not necessary to install an external database server. The project creates and uses the `instance/app.db` file.

## Required Structure

The following files and directories must remain in the project root:

- `app.py`: entry point for the Flask application.
- `config.py`: configures application variables, the database, and the timezone.
- `requirements.txt`: lists the project dependencies.
- `schema.sql`: contains the initial SQLite database schema.
- `app_core/`: Python package containing the application's helpers.
- `templates/`: directory used by Flask for HTML templates.
- `static/`: directory used by Flask for static files.
- `instance/`: directory used for the SQLite database.

When executed from the project root, the `flask` command discovers `app.py`. Run the steps below from the directory that contains these files.

## Installation and Execution on Windows

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Initialize the database with the `schema.sql` schema:

```powershell
flask init-db
```

Start the Flask server:

```powershell
flask run
```

The application is available at `http://127.0.0.1:5000/` by default.

## Optional Configuration

Configuration values can be changed through environment variables or by adding them to a `.env` file in the project root:

- `SECRET_KEY`: key used by Flask for sessions and security-related features.
- `DATABASE_PATH`: absolute or relative path to the SQLite database. The default is `instance/app.db`.
- `SCHEMA_PATH`: path to the SQL schema. The default is `schema.sql`.
- `TIMEZONE_NAME`: timezone used by the application. The default is `America/Sao_Paulo`.
- `DEBUG`: enables or disables development mode.

Example `.env` file:

```env
SECRET_KEY=a-different-secret-key
DATABASE_PATH=instance/app.db
SCHEMA_PATH=schema.sql
TIMEZONE_NAME=America/Sao_Paulo
DEBUG=False
```

## Timezone Helpers

The `app_core/timezone.py` module provides simple helpers for working with dates and timezones.

### Default timezone

The default timezone is `America/Sao_Paulo`. If no timezone is provided or the timezone name is invalid, the helpers use this default.

### Available functions

- `get_timezone(tz_name=None)` - returns a `ZoneInfo` timezone.
- `now_br(tz_name=None)` - returns the current datetime for the timezone.
- `today_str_br(tz_name=None)` - returns today's date in `YYYY-MM-DD` format.
- `now_iso_br(tz_name=None)` - returns the current datetime in ISO format.
- `parse_date_str(date_str)` - parses a `YYYY-MM-DD` string into a `date`.
- `add_days_str(date_str, days)` - adds a positive number of days to a date and returns `YYYY-MM-DD`.

### Example

```python
from app_core.timezone import today_str_br, now_iso_br, add_days_str

today = today_str_br()
current_time = now_iso_br()
next_week = add_days_str(today, 7)
```

## Database Helpers

The `app_core/db.py` module manages the application's SQLite database connection and initialization.

It reads the database and schema paths from the Flask configuration:

- `DATABASE_PATH` - location of the SQLite database file.
- `SCHEMA_PATH` - location of the SQL schema file.

### Available functions

- `get_db()` - returns a connection shared for the current Flask application context.
- `close_db()` - closes the connection after the application context ends.
- `init_db()` - executes the configured schema file to initialize the database.
- `init_app(app)` - registers database cleanup and the `flask init-db` command.

Initialize the database from the terminal with:

```bash
flask init-db
```
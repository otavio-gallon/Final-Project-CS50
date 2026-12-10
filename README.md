# Final Project CS50
#### Video Demo:  <URL HERE>
#### Description:

This is my final project of the CS50 harvard course.

The initial ideia is a web-based application using JavaScript, Python, and SQL.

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
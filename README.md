# Final Project CS50
#### Video Demo:  <URL HERE>
#### Description:

This is my final project of the CS50 harvard course.

The initial ideia is a web-based application using JavaScript, Python, and SQL.

## Requirements to Run the Project

- Python 3.10 or higher.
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

Create the initial master account:

```powershell
flask register-master
```

The default master credentials are:

- Email: `master@master.com`
- Password: `1234@Pass`

>[!IMPORTANT]
>This command does not validate whether the email address is active or capable of receiving messages.

To choose a different password, pass it as an argument:

```powershell
flask register-master "your-email" "your-password"
```

>[!CAUTION]
Change the default email/password before deploying the application.

Start the Flask server:

```powershell
flask run
```

The application is available at `http://127.0.0.1:5000/` by default.

## Authentication and User Roles

The application currently provides login, logout, master-user setup, session validation, and role-based route protection.

- `/login`: login page and credential submission.
- `/logout`: clears the current session.
- `/operator`: operator dashboard; requires the `operator` role.
- `/admin`: administrator dashboard; requires the `admin` role.
- `/master`: master dashboard; requires the `master` role.
- `/`: redirects the authenticated user to the dashboard matching their role.

Active users are stored in SQLite. Passwords are hashed with Werkzeug, and role checks are enforced by Flask decorators.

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

## Authentication Helpers

The `app_core/auth.py` module contains authentication, authorization, password validation, and user-registration helpers.

Passwords are hashed with Werkzeug. Login sessions store the active user's ID and role, and the role decorators enforce access to protected routes.

### Available functions

- `auth_user_id(user_id)` - verifies that a user ID belongs to an active account.
- `login_required(function)` - Flask decorator that redirects unauthenticated or inactive users to the login page.
- `role_required(role)` - Flask decorator that restricts a route to a specific user role.
- `registred_email(email)` - checks whether an active account is registered with the email.
- `auth_email(email)` - validates and normalizes an email, then checks whether it is registered.
- `get_password_hash(email)` - retrieves the password hash for an active account.
- `auth_pass(password, email)` - compares a submitted password with the stored password hash.
- `validate_password_strenght(password)` - verifies the password length and character requirements.
- `log_user_in(email, password)` - authenticates a user, creates the session, and redirects by role.
- `log_user_out()` - clears the current user session.
- `resgister_user(name, email, password, role)` - validates and inserts a new user.

### Example

```python
from app_core.auth import login_required, role_required

@login_required
@role_required("admin")
def admin_dashboard():
    return "Admin dashboard"
```

## Database Insert Helpers

The `app_core/insert_db.py` module contains data-insertion helpers currently focused on brands.

### Available functions

- `new_brand(brand_name)` - verifies that the current session belongs to an admin, inserts a brand, commits the transaction, and handles duplicate, operational, and unexpected database errors.

The function flashes success or error feedback and redirects to the `brands` route. That route must be registered if this helper is called from a Flask application.

### Example

```python
from app_core.insert_db import new_brand

response = new_brand("Example Brand")
```

## Work-Order Module

The `app_core/work_orders.py` module is reserved for work-order database operations. It currently imports the database module and SQLite exception types as a starting structure, but does not yet provide implemented work-order functions.

Implementations should use `app_core.db.get_db()` and follow the existing database transaction and error-handling patterns.

### Available functions

No public functions are currently implemented in this module.

## Package Initializer

The `app_core/__init__.py` file marks `app_core` as a Python package. It currently contains no application initialization code.

### Available functions

No public functions are currently implemented in this module.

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

### Example

```bash
flask init-db
```

## Utils Module

The `app_core/utils.py` module provides shared utility helpers for forms and application feedback. Additional reusable functions may be added here as the project grows.

This helper is used to provide database and validation errors without exposing password values in the interface.

### Available functions

- `flash_data_and_error(message, form_data, ignore=("password",))` - shows an error message and restores non-sensitive submitted values as Flask flash categories. Sensitive fields such as `password` are excluded by default.

### Example

```python
from app_core.utils import flash_data_and_error

form_data = {"name": "Example", "password": "secret"}
flash_data_and_error("Could not save the form.", form_data)
```
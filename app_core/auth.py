from functools import wraps

from flask import redirect, session, url_for

from app_core.db import get_db


def auth_user(user_id) -> bool:
    try:
        user_id = int(user_id)
    except ValueError:
        return False

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ? AND is_active = 1", (user_id,)).fetchone()
    if not user:  # noqa: SIM103
        return False
    return True


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id or not auth_user(user_id):
            session.clear()
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# def auth_username():


# def auth_pass_hash():
"""Date and timezone helpers for the application.

The default timezone is America/Sao_Paulo. Invalid or missing timezone names
fall back to this timezone.
"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DEFAULT_TIMEZONE = "America/Sao_Paulo"


def get_timezone(tz_name: str | None = None) -> ZoneInfo:
    """Return a timezone, falling back to DEFAULT_TIMEZONE."""
    if not tz_name:
        return ZoneInfo(DEFAULT_TIMEZONE)
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        return ZoneInfo(DEFAULT_TIMEZONE)


def now_br(tz_name: str | None = None) -> datetime:
    """Return the current datetime in the specified timezone."""
    return datetime.now(get_timezone(tz_name))


def today_str_br(tz_name: str | None = None) -> str:
    """Return today's date in YYYY-MM-DD format."""
    return now_br(tz_name).strftime("%Y-%m-%d")


def now_iso_br(tz_name: str | None = None) -> str:
    """Return the current datetime as an ISO-formatted string."""
    return now_br(tz_name).isoformat()


def parse_date_str(date_str: str) -> date:
    """Parse a YYYY-MM-DD string and return a date."""
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def add_days_str(date_str: str, days: int) -> str:
    """Add positive number of days to a YYYY-MM-DD date string."""
    if days <= 0:
        raise ValueError("days must be greater than 0")
    target_date = parse_date_str(date_str) + timedelta(days=days)
    return target_date.strftime("%Y-%m-%d")

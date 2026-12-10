from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DEFAULT_TIMEZONE = "America/Sao_Paulo"


# return a new object from the specified timezone, but if timezone not specified
# or not found return the object from the DEFAULT_TIMEZONE
def get_timezone(tz_name: str | None = None) -> ZoneInfo:
    if not tz_name:
        return ZoneInfo(DEFAULT_TIMEZONE)
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        return ZoneInfo(DEFAULT_TIMEZONE)


# return the current datetime based in the specified timezone
def now_br(tz_name: str | None = None) -> datetime:
    return datetime.now(get_timezone(tz_name))


# return the current day in string format
def today_str_br(tz_name: str | None = None) -> str:
    return now_br(tz_name).strftime("%Y-%m-%d")


# return the current timestamp in string format
def now_iso_br(tz_name: str | None = None) -> str:
    return now_br(tz_name).isoformat()


# return a date object from a string formated date
def parse_date_str(date_str: str) -> date:
    return datetime.strptime(date_str, "%Y-%m-%d").date()


# calculate a date after a specified number of days and return it in a string format
def add_days_str(date_str: str, days: int) -> str:
    if days <= 0:
        raise ValueError("days must be greater than 0")
    target_date = parse_date_str(date_str) + timedelta(days=days)
    return target_date.strftime("%Y-%m-%d")

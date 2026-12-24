"""Checks what the user typed. Every function raises ValueError with a
message that can be shown on the page."""
import math
import re
from datetime import datetime, timedelta


def required(text, label):
    text = text.strip()
    if not text:
        raise ValueError(f"{label} is required.")
    return text


def parse_value(text):
    """Turn "7.4" or "7,4" into a number."""
    text = required(text, "Value")
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        value = math.nan
    if not math.isfinite(value):
        raise ValueError("Value must be a number, for example 7.4.")
    return value


def parse_datetime(text):
    text = required(text, "Collection time")
    try:
        time = datetime.fromisoformat(text).replace(tzinfo=None)
    except ValueError:
        raise ValueError("Collection time is not a valid date and time.") from None
    # One day of tolerance: in Docker the clock runs in UTC, the user's does not.
    if time > datetime.now() + timedelta(days=1):
        raise ValueError("Collection time is in the future.")
    return time.strftime("%Y-%m-%dT%H:%M")


def parse_username(text):
    text = required(text, "Username")
    if not re.fullmatch(r"[\w.-]{2,30}", text):
        raise ValueError(
            "Username can have 2 to 30 letters, digits, dots, hyphens and underscores.")
    return text

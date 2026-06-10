"""Flexible print-time parsing."""

import re


class TimeParseError(ValueError):
    """Raised when a print time cannot be parsed."""


_TOKEN_RE = re.compile(
    r"(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>hours?|hrs?|hr|h|minutes?|mins?|min|m)",
    re.IGNORECASE,
)


def parse_time_to_hours(value):
    """Parse time input into decimal hours.

    Supported forms include:
    - 5.5
    - 5h30m
    - 330m
    - 5:30
    """
    if isinstance(value, (int, float)):
        hours = float(value)
        _validate_positive(hours, value)
        return hours

    text = str(value).strip().lower()
    if not text:
        raise TimeParseError("Print time is required.")

    if ":" in text:
        return _parse_colon_time(text)

    if any(ch.isalpha() for ch in text):
        return _parse_unit_time(text)

    try:
        hours = float(text)
    except ValueError:
        raise TimeParseError("Use a time like 5.5, 5h30m, 330m, or 5:30.")

    _validate_positive(hours, value)
    return hours


def _parse_colon_time(text):
    parts = text.split(":")
    if len(parts) not in (2, 3):
        raise TimeParseError("Use H:MM or H:MM:SS for colon time.")

    try:
        numbers = [float(part) for part in parts]
    except ValueError:
        raise TimeParseError("Use only numbers in colon time, like 5:30.")

    if len(parts) == 2:
        hours, minutes = numbers
        seconds = 0.0
    else:
        hours, minutes, seconds = numbers

    if minutes < 0 or minutes >= 60 or seconds < 0 or seconds >= 60:
        raise TimeParseError("Minutes and seconds must be between 0 and 59.")

    total = hours + minutes / 60.0 + seconds / 3600.0
    _validate_positive(total, text)
    return total


def _parse_unit_time(text):
    matches = list(_TOKEN_RE.finditer(text))
    if not matches:
        raise TimeParseError("Use a time like 5h30m, 330m, or 5.5.")

    residual = _TOKEN_RE.sub("", text).strip()
    if residual:
        raise TimeParseError("Use a time like 5h30m, 330m, or 5.5.")

    total = 0.0
    for match in matches:
        number = float(match.group("value"))
        unit = match.group("unit").lower()
        if unit.startswith("h"):
            total += number
        else:
            total += number / 60.0

    _validate_positive(total, text)
    return total


def _validate_positive(hours, original):
    if hours <= 0:
        raise TimeParseError("Print time must be greater than zero.")

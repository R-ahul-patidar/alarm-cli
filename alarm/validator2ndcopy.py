"""
validator.py
============
Stateless input-validation functions for the Alarm Clock CLI application.

All public functions return a consistent tuple:
  (is_valid: bool, error_message: str)

For validate_repeat_days a third element carries the parsed result:
  (is_valid: bool, error_message: str, parsed_days: list[int])

No I/O, no side effects, no global state mutations.
"""

from __future__ import annotations

import re
from typing import Optional

from config.constants import DAY_MAP, MSG_INVALID_DAY, MSG_INVALID_ID, MSG_INVALID_TIME


# ---------------------------------------------------------------------------
# Compiled patterns
# ---------------------------------------------------------------------------

# Matches exactly "HH:MM" — two digits, colon, two digits.
_TIME_PATTERN = re.compile(r"^\d{2}:\d{2}$")


# ---------------------------------------------------------------------------
# Public validators
# ---------------------------------------------------------------------------


def validate_time(time_str: str) -> tuple[bool, str]:
    """
    Validate a time string in HH:MM 24-hour format.

    Rules
    -----
    - Must be a non-empty string.
    - Must match the pattern DD:DD (exactly two digits on each side).
    - Hour must be in the range 00–23.
    - Minute must be in the range 00–59.

    Parameters
    ----------
    time_str : str
        The raw time string entered by the user.

    Returns
    -------
    (True, "")
        Input is valid.
    (False, error_message)
        Input is invalid; error_message describes the problem.
    """
    if not time_str or not time_str.strip():
        return False, MSG_INVALID_TIME

    time_str = time_str.strip()

    if not _TIME_PATTERN.match(time_str):
        return False, MSG_INVALID_TIME

    hour_str, minute_str = time_str.split(":")
    hour = int(hour_str)
    minute = int(minute_str)

    if hour < 0 or hour > 23:
        return False, MSG_INVALID_TIME

    if minute < 0 or minute > 59:
        return False, MSG_INVALID_TIME

    return True, ""


def validate_alarm_id(
    id_str: str,
    existing_ids: list[int],
) -> tuple[bool, str]:
    """
    Validate that *id_str* represents a positive integer that exists in
    *existing_ids*.

    Rules
    -----
    - Must be a non-empty string.
    - Must be parseable as a positive integer (>= 1).
    - The parsed integer must appear in *existing_ids*.

    Parameters
    ----------
    id_str : str
        The raw ID string entered by the user.
    existing_ids : list[int]
        Current list of valid alarm IDs held by AlarmManager.

    Returns
    -------
    (True, "")
        Input is valid.
    (False, error_message)
        Input is invalid; error_message describes the problem.
    """
    if not id_str or not id_str.strip():
        return False, MSG_INVALID_ID.format(value=id_str)

    id_str = id_str.strip()

    try:
        alarm_id = int(id_str)
    except ValueError:
        return False, MSG_INVALID_ID.format(value=id_str)

    if alarm_id <= 0:
        return False, MSG_INVALID_ID.format(value=id_str)

    if alarm_id not in existing_ids:
        from config.constants import MSG_ALARM_NOT_FOUND
        return False, MSG_ALARM_NOT_FOUND.format(id=alarm_id)

    return True, ""


def validate_repeat_days(
    days_input: list[str],
) -> tuple[bool, str, list[int]]:
    """
    Validate and parse a list of weekday strings into integers.

    Accepts both full weekday names ('Monday') and short codes ('Mon'),
    case-insensitively.  An empty list is valid and represents a one-time
    alarm.  Duplicate entries are silently deduplicated.

    Parameters
    ----------
    days_input : list[str]
        List of day strings provided by the user.

    Returns
    -------
    (True, "", [int, ...])
        All inputs are valid; third element is sorted list of weekday ints.
    (False, error_message, [])
        One or more inputs are invalid; third element is empty list.
    """
    if not days_input:
        # Empty list = one-time alarm, always valid.
        return True, "", []

    parsed: set[int] = set()

    for day in days_input:
        normalised = day.strip().lower()
        if not normalised:
            continue  # skip blank entries inside the list
        if normalised not in DAY_MAP:
            return False, MSG_INVALID_DAY.format(day=day.strip()), []
        parsed.add(DAY_MAP[normalised])

    return True, "", sorted(parsed)

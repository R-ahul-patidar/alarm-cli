"""
constants.py
============
Centralized configuration and constants for the Alarm Clock CLI application.

All user-facing strings, default values, and configuration parameters are
defined here. No other module should define hard-coded strings or magic
numbers — they must reference this module instead.
"""

# ---------------------------------------------------------------------------
# Application metadata
# ---------------------------------------------------------------------------

APP_NAME = "Alarm Clock CLI"
APP_VERSION = "1.0"

# ---------------------------------------------------------------------------
# Time configuration
# ---------------------------------------------------------------------------

TIME_FORMAT = "%H:%M"           # 24-hour HH:MM format used throughout

# ---------------------------------------------------------------------------
# Alarm defaults
# ---------------------------------------------------------------------------

DEFAULT_LABEL = "Alarm"         # Label used when user provides none
DEFAULT_STATUS = True           # True = Enabled at creation
SNOOZE_MINUTES = 5              # Fixed snooze duration (minutes)

# ---------------------------------------------------------------------------
# Day configuration
# ---------------------------------------------------------------------------

VALID_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

SHORT_DAYS = [
    "Mon",
    "Tue",
    "Wed",
    "Thu",
    "Fri",
    "Sat",
    "Sun",
]

# Maps every accepted day string (full name or short code, lower-cased) to
# a weekday integer where 0 = Monday and 6 = Sunday.
# Keys cover both full names and short codes, all lower-cased for
# case-insensitive lookup.
DAY_MAP: dict[str, int] = {
    # Full names
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
    # Short codes
    "mon": 0,
    "tue": 1,
    "wed": 2,
    "thu": 3,
    "fri": 4,
    "sat": 5,
    "sun": 6,
}

# Reverse mapping: weekday integer -> short display code (for output)
DAY_INT_TO_SHORT: dict[int, str] = {
    0: "Mon",
    1: "Tue",
    2: "Wed",
    3: "Thu",
    4: "Fri",
    5: "Sat",
    6: "Sun",
}

# ---------------------------------------------------------------------------
# CLI commands
# ---------------------------------------------------------------------------

COMMANDS = [
    "add",
    "edit",
    "delete",
    "list",
    "enable",
    "disable",
    "snooze",
    "stop",
    "help",
    "exit",
]

PROMPT = "> "

# ---------------------------------------------------------------------------
# Display / table configuration
# ---------------------------------------------------------------------------

TABLE_HEADERS = ["ID", "Time", "Label", "Repeat", "Status"]

# Column widths used for tabular output
COL_WIDTH_ID = 4
COL_WIDTH_TIME = 6
COL_WIDTH_LABEL = 20
COL_WIDTH_REPEAT = 25
COL_WIDTH_STATUS = 10

# One-time alarm repeat display string
REPEAT_ONCE = "Once"

# ---------------------------------------------------------------------------
# Status strings
# ---------------------------------------------------------------------------

STATUS_ENABLED = "Enabled"
STATUS_DISABLED = "Disabled"

# ---------------------------------------------------------------------------
# User-facing messages
# ---------------------------------------------------------------------------

MSG_NO_ALARMS = "No alarms configured."
MSG_ALARM_NOT_FOUND = "Error: Alarm with ID {id} not found."
MSG_INVALID_TIME = "Error: Invalid time format. Use HH:MM (24-hour, e.g. 07:30)."
MSG_INVALID_DAY = "Error: '{day}' is not a valid weekday."
MSG_INVALID_ID = "Error: '{value}' is not a valid alarm ID."
MSG_ALARM_NOT_RINGING = "Error: Alarm {id} is not currently ringing."
MSG_ALARM_ADDED = "Alarm {id} added successfully."
MSG_ALARM_UPDATED = "Alarm {id} updated successfully."
MSG_ALARM_DELETED = "Alarm {id} deleted."
MSG_ALARM_ENABLED = "Alarm {id} enabled."
MSG_ALARM_DISABLED = "Alarm {id} disabled."
MSG_ALARM_SNOOZED = "Alarm {id} snoozed for {minutes} minutes."
MSG_ALARM_STOPPED = "Alarm {id} stopped."
MSG_UNKNOWN_COMMAND = "Unknown command '{cmd}'. Type 'help' for a list of commands."
MSG_CONFIRM_DELETE = "Are you sure you want to delete alarm {id}? [y/N]: "
MSG_GOODBYE = "Goodbye!"
MSG_WELCOME = f"Welcome to {APP_NAME} v{APP_VERSION}"
MSG_WELCOME_HINT = "Type 'help' for a list of commands."
MSG_EXIT_INTERRUPT = "\nInterrupted. Exiting..."

# Alarm trigger alert (printed when an alarm fires)
MSG_ALARM_RINGING = (
    "\n"
    + "=" * 50 + "\n"
    + "  *** ALARM RINGING ***\n"
    + "  ID:    {id}\n"
    + "  Label: {label}\n"
    + "  Time:  {time}\n"
    + "=" * 50 + "\n"
    + "  Type 'stop {id}' or 'snooze {id}' to respond.\n"
    + "=" * 50
)

# ---------------------------------------------------------------------------
# Help text
# ---------------------------------------------------------------------------

HELP_TEXT = """
Available commands:
  add      Create a new alarm
  edit     Modify an existing alarm by ID
  delete   Remove an alarm by ID
  list     Show all configured alarms
  enable   Enable an alarm by ID
  disable  Disable an alarm by ID
  snooze   Snooze a ringing alarm by ID ({snooze} min)
  stop     Stop a ringing alarm by ID
  help     Show this help message
  exit     Quit the application
""".format(snooze=SNOOZE_MINUTES)

"""
alarm.py
========
Core Alarm data model for the Alarm Clock CLI application.

Defines:
  - AlarmStatus  — whether an alarm is enabled or disabled.
  - AlarmState   — runtime state (idle, ringing, or snoozed).
  - Alarm        — the primary data class representing a single alarm.

No I/O, no printing, no side effects — pure business logic only.
"""

from __future__ import annotations

import itertools
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional

from config.constants import (
    DAY_INT_TO_SHORT,
    DEFAULT_LABEL,
    DEFAULT_STATUS,
    REPEAT_ONCE,
    SNOOZE_MINUTES,
    STATUS_DISABLED,
    STATUS_ENABLED,
    TIME_FORMAT,
)


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------


class AlarmStatus(Enum):
    """Indicates whether an alarm participates in scheduling."""

    ENABLED = auto()
    DISABLED = auto()


class AlarmState(Enum):
    """Runtime state of an alarm during a session."""

    IDLE = auto()      # Waiting for its next scheduled time.
    RINGING = auto()   # Currently alerting the user.
    SNOOZED = auto()   # Temporarily deferred; will ring again later.


# ---------------------------------------------------------------------------
# ID generator
# ---------------------------------------------------------------------------

_id_counter = itertools.count(start=1)


def _next_id() -> int:
    """Return the next unique, monotonically increasing alarm ID."""
    return next(_id_counter)


# ---------------------------------------------------------------------------
# Alarm class
# ---------------------------------------------------------------------------


class Alarm:
    """
    Represents a single alarm with scheduling, status, and runtime state.

    Attributes
    ----------
    alarm_id : int
        Auto-assigned unique identifier for this session.
    time : str
        Alarm trigger time in HH:MM 24-hour format.
    label : str
        Human-readable name for the alarm.
    repeat_days : list[int]
        Weekday integers (0 = Monday … 6 = Sunday) on which the alarm
        repeats.  An empty list means a one-time alarm.
    status : AlarmStatus
        Whether the alarm is enabled (participates in scheduling) or not.
    state : AlarmState
        Current runtime state (IDLE, RINGING, or SNOOZED).
    snooze_until : datetime | None
        When set, the alarm will not ring until this datetime has passed.
    """

    def __init__(
        self,
        time: str,
        label: Optional[str] = None,
        repeat_days: Optional[list[int]] = None,
        status: Optional[AlarmStatus] = None,
    ) -> None:
        """
        Initialise a new Alarm instance.

        Parameters
        ----------
        time : str
            Alarm time in HH:MM 24-hour format.  Must be pre-validated.
        label : str, optional
            Descriptive name.  Defaults to DEFAULT_LABEL.
        repeat_days : list[int], optional
            Sorted list of weekday integers.  Defaults to [] (one-time).
        status : AlarmStatus, optional
            Initial status.  Defaults to ENABLED when DEFAULT_STATUS is True.
        """
        self.alarm_id: int = _next_id()
        self.time: str = time
        self.label: str = label if label is not None else DEFAULT_LABEL
        self.repeat_days: list[int] = (
            sorted(set(repeat_days)) if repeat_days else []
        )
        self.status: AlarmStatus = (
            status
            if status is not None
            else (AlarmStatus.ENABLED if DEFAULT_STATUS else AlarmStatus.DISABLED)
        )
        self.state: AlarmState = AlarmState.IDLE
        self.snooze_until: Optional[datetime] = None

    # ------------------------------------------------------------------
    # Status helpers
    # ------------------------------------------------------------------

    def enable(self) -> None:
        """Set alarm status to ENABLED."""
        self.status = AlarmStatus.ENABLED

    def disable(self) -> None:
        """Set alarm status to DISABLED."""
        self.status = AlarmStatus.DISABLED

    def is_enabled(self) -> bool:
        """Return True if the alarm is currently enabled."""
        return self.status == AlarmStatus.ENABLED

    # ------------------------------------------------------------------
    # State helpers
    # ------------------------------------------------------------------

    def is_ringing(self) -> bool:
        """Return True if the alarm is currently in RINGING state."""
        return self.state == AlarmState.RINGING

    def is_snoozed(self) -> bool:
        """Return True if the alarm is currently in SNOOZED state."""
        return self.state == AlarmState.SNOOZED

    def set_ringing(self) -> None:
        """Transition the alarm to RINGING state."""
        self.state = AlarmState.RINGING

    def set_idle(self) -> None:
        """Transition the alarm to IDLE state and clear any active snooze."""
        self.state = AlarmState.IDLE
        self.snooze_until = None

    def snooze(self, minutes: int = SNOOZE_MINUTES) -> None:
        """
        Defer the current occurrence by *minutes*.

        Transitions state to SNOOZED and records when the alarm should
        re-ring.  Future repeat-day occurrences are unaffected.

        Parameters
        ----------
        minutes : int
            Number of minutes to snooze.  Defaults to SNOOZE_MINUTES.
        """
        self.state = AlarmState.SNOOZED
        self.snooze_until = datetime.now() + timedelta(minutes=minutes)

    # ------------------------------------------------------------------
    # Scheduling helpers
    # ------------------------------------------------------------------

    def _alarm_time_today(self, reference: datetime) -> datetime:
        """Return a datetime combining *reference* date with this alarm's time."""
        hour, minute = map(int, self.time.split(":"))
        return reference.replace(hour=hour, minute=minute, second=0, microsecond=0)

    def get_next_occurrence(
        self, from_dt: Optional[datetime] = None
    ) -> Optional[datetime]:
        """
        Return the next datetime at which this alarm would trigger.

        Parameters
        ----------
        from_dt : datetime, optional
            Reference point.  Defaults to now.

        Returns
        -------
        datetime or None
            Next trigger datetime, or None for a one-time alarm whose time
            has already passed.
        """
        now = from_dt if from_dt is not None else datetime.now()
        alarm_today = self._alarm_time_today(now)

        if not self.repeat_days:
            # One-time alarm
            if now <= alarm_today:
                return alarm_today
            return None

        # Repeating alarm — search up to 7 days ahead
        for days_ahead in range(8):
            candidate = now + timedelta(days=days_ahead)
            candidate_time = self._alarm_time_today(candidate)
            if candidate.weekday() in self.repeat_days:
                # Today counts only if the alarm time hasn't passed yet
                if days_ahead == 0 and now > candidate_time:
                    continue
                return candidate_time

        return None  # Should never reach here for a valid repeat_days list

    def should_trigger(self, now: Optional[datetime] = None) -> bool:
        """
        Return True if this alarm should fire at *now*.

        Conditions that must ALL be true:
          1. Alarm is ENABLED.
          2. Alarm is in IDLE state (not already ringing).
          3. The current HH:MM matches the alarm's scheduled time.
          4. Today's weekday is in repeat_days, OR repeat_days is empty
             (one-time alarm that has not yet triggered).
          5. snooze_until is None, or the snooze period has expired.

        Parameters
        ----------
        now : datetime, optional
            Reference time.  Defaults to datetime.now().
        """
        current = now if now is not None else datetime.now()

        if not self.is_enabled():
            return False

        # A ringing alarm never re-triggers until stopped/snoozed.
        if self.state == AlarmState.RINGING:
            return False

        # A snoozed alarm re-rings as soon as snooze_until has passed,
        # regardless of the current HH:MM (which will differ from alarm time).
        if self.state == AlarmState.SNOOZED:
            if self.snooze_until is None or current < self.snooze_until:
                return False  # Snooze still active.
            return True       # Snooze expired → re-ring immediately.

        # IDLE state: normal time/day check.
        # (snooze_until should be None when IDLE, but guard just in case.)
        if self.snooze_until is not None and current < self.snooze_until:
            return False

        # Check HH:MM match.
        if current.strftime(TIME_FORMAT) != self.time:
            return False

        # Check day match.
        if self.repeat_days and current.weekday() not in self.repeat_days:
            return False

        return True

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    def repeat_display(self) -> str:
        """
        Return a human-readable string of repeat days.

        Returns 'Once' for one-time alarms, otherwise a comma-separated
        list of short day codes (e.g. 'Mon, Wed, Fri').
        """
        if not self.repeat_days:
            return REPEAT_ONCE
        return ", ".join(DAY_INT_TO_SHORT[d] for d in sorted(self.repeat_days))

    def status_display(self) -> str:
        """Return 'Enabled' or 'Disabled' as a display string."""
        return STATUS_ENABLED if self.is_enabled() else STATUS_DISABLED

    def to_display_dict(self) -> dict:
        """
        Return a dict with display-ready strings for all table columns.

        Keys match TABLE_HEADERS: 'ID', 'Time', 'Label', 'Repeat', 'Status'.
        """
        return {
            "ID": str(self.alarm_id),
            "Time": self.time,
            "Label": self.label,
            "Repeat": self.repeat_display(),
            "Status": self.status_display(),
        }

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"Alarm(id={self.alarm_id}, time={self.time!r}, "
            f"label={self.label!r}, repeat={self.repeat_days}, "
            f"status={self.status.name}, state={self.state.name})"
        )

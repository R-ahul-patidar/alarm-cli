"""
manager.py
==========
AlarmManager — single source of truth for all in-memory alarm data.

Responsibilities
----------------
- Store and retrieve Alarm instances keyed by unique integer ID.
- Provide CRUD operations: add, edit, delete, list, get.
- Provide status helpers: enable, disable.
- Provide scheduler helpers: get_all_enabled, get_ringing_alarms.
- Delegate all input validation to alarm/validator.py.
- Raise ValueError / KeyError with descriptive messages on failure.

No I/O, no printing, no threading — pure business logic only.
"""

from __future__ import annotations

from typing import Optional

from alarm.alarm import Alarm, AlarmState, AlarmStatus
from alarm.validator import validate_time
from config.constants import MSG_ALARM_NOT_FOUND


class AlarmManager:
    """
    Manages the in-memory collection of alarms for the current session.

    All alarms are lost when the application exits (in-memory only).

    Attributes
    ----------
    _alarms : dict[int, Alarm]
        Internal storage mapping alarm ID -> Alarm instance.
    """

    def __init__(self) -> None:
        """Initialise an empty AlarmManager."""
        self._alarms: dict[int, Alarm] = {}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_or_raise(self, alarm_id: int) -> Alarm:
        """
        Return the Alarm for *alarm_id*, raising KeyError if not found.

        Parameters
        ----------
        alarm_id : int
            The alarm ID to look up.

        Raises
        ------
        KeyError
            If no alarm with *alarm_id* exists.
        """
        alarm = self._alarms.get(alarm_id)
        if alarm is None:
            raise KeyError(MSG_ALARM_NOT_FOUND.format(id=alarm_id))
        return alarm

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    def add_alarm(
        self,
        time: str,
        label: Optional[str] = None,
        repeat_days: Optional[list[int]] = None,
        status: Optional[AlarmStatus] = None,
    ) -> Alarm:
        """
        Create a new alarm and store it in memory.

        Parameters
        ----------
        time : str
            Alarm time in HH:MM 24-hour format.
        label : str, optional
            Human-readable name.  Defaults to DEFAULT_LABEL.
        repeat_days : list[int], optional
            Weekday integers (0 = Mon … 6 = Sun).  Empty = one-time alarm.
        status : AlarmStatus, optional
            Initial status.  Defaults to ENABLED.

        Returns
        -------
        Alarm
            The newly created alarm.

        Raises
        ------
        ValueError
            If *time* fails validation.
        """
        valid, error = validate_time(time)
        if not valid:
            raise ValueError(error)

        alarm = Alarm(
            time=time,
            label=label,
            repeat_days=repeat_days,
            status=status,
        )
        self._alarms[alarm.alarm_id] = alarm
        return alarm

    def edit_alarm(
        self,
        alarm_id: int,
        time: Optional[str] = None,
        label: Optional[str] = None,
        repeat_days: Optional[list[int]] = None,
        status: Optional[AlarmStatus] = None,
    ) -> Alarm:
        """
        Update one or more fields of an existing alarm.

        Only fields with non-None values are updated; passing None for a
        field leaves that field unchanged.

        Parameters
        ----------
        alarm_id : int
            The ID of the alarm to edit.
        time : str, optional
            New time in HH:MM format.  Validated before applying.
        label : str, optional
            New label string.
        repeat_days : list[int], optional
            New list of weekday integers.
        status : AlarmStatus, optional
            New status value.

        Returns
        -------
        Alarm
            The updated alarm.

        Raises
        ------
        KeyError
            If no alarm with *alarm_id* exists.
        ValueError
            If a new *time* value fails validation.
        """
        alarm = self._get_or_raise(alarm_id)

        if time is not None:
            valid, error = validate_time(time)
            if not valid:
                raise ValueError(error)
            alarm.time = time

        if label is not None:
            alarm.label = label

        if repeat_days is not None:
            alarm.repeat_days = sorted(set(repeat_days))

        if status is not None:
            alarm.status = status

        return alarm

    def delete_alarm(self, alarm_id: int) -> Alarm:
        """
        Remove an alarm from memory and return it.

        If the alarm is currently ringing, it is stopped (set to IDLE)
        before removal so that the scheduler does not hold a stale reference.

        Parameters
        ----------
        alarm_id : int
            The ID of the alarm to delete.

        Returns
        -------
        Alarm
            The deleted alarm object (caller may inspect it if needed).

        Raises
        ------
        KeyError
            If no alarm with *alarm_id* exists.
        """
        alarm = self._get_or_raise(alarm_id)

        # Stop a ringing alarm immediately upon deletion.
        if alarm.is_ringing() or alarm.is_snoozed():
            alarm.set_idle()

        del self._alarms[alarm_id]
        return alarm

    def get_alarm(self, alarm_id: int) -> Alarm:
        """
        Return the alarm with *alarm_id*.

        Parameters
        ----------
        alarm_id : int
            The ID of the alarm to retrieve.

        Returns
        -------
        Alarm

        Raises
        ------
        KeyError
            If no alarm with *alarm_id* exists.
        """
        return self._get_or_raise(alarm_id)

    def list_alarms(self) -> list[Alarm]:
        """
        Return all alarms sorted by ID in ascending order.

        Returns
        -------
        list[Alarm]
            Sorted list; empty list if no alarms are configured.
        """
        return sorted(self._alarms.values(), key=lambda a: a.alarm_id)

    # ------------------------------------------------------------------
    # Status helpers
    # ------------------------------------------------------------------

    def enable_alarm(self, alarm_id: int) -> Alarm:
        """
        Enable the alarm identified by *alarm_id*.

        Parameters
        ----------
        alarm_id : int

        Returns
        -------
        Alarm
            The updated alarm.

        Raises
        ------
        KeyError
            If no alarm with *alarm_id* exists.
        """
        alarm = self._get_or_raise(alarm_id)
        alarm.enable()
        return alarm

    def disable_alarm(self, alarm_id: int) -> Alarm:
        """
        Disable the alarm identified by *alarm_id*.

        Parameters
        ----------
        alarm_id : int

        Returns
        -------
        Alarm
            The updated alarm.

        Raises
        ------
        KeyError
            If no alarm with *alarm_id* exists.
        """
        alarm = self._get_or_raise(alarm_id)
        alarm.disable()
        return alarm

    # ------------------------------------------------------------------
    # Scheduler helpers
    # ------------------------------------------------------------------

    def get_all_enabled(self) -> list[Alarm]:
        """
        Return all alarms that are currently enabled.

        Used by AlarmScheduler to determine which alarms to evaluate on
        each tick.

        Returns
        -------
        list[Alarm]
        """
        return [a for a in self._alarms.values() if a.is_enabled()]

    def get_ringing_alarms(self) -> list[Alarm]:
        """
        Return all alarms that are currently in RINGING state.

        Returns
        -------
        list[Alarm]
        """
        return [a for a in self._alarms.values() if a.is_ringing()]

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    def alarm_ids(self) -> list[int]:
        """
        Return a sorted list of all current alarm IDs.

        Used by the CLI for ID validation before performing operations.

        Returns
        -------
        list[int]
        """
        return sorted(self._alarms.keys())

    def __len__(self) -> int:
        """Return the number of alarms currently managed."""
        return len(self._alarms)

    def __repr__(self) -> str:
        return f"AlarmManager(count={len(self._alarms)})"

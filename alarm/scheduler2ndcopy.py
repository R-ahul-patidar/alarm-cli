"""
scheduler.py
============
AlarmScheduler — background thread that monitors system time and triggers alarms.

Design
------
- Runs in a daemon thread so it exits automatically when the main thread ends.
- Ticks every second; does real work only when the minute changes or when a
  snoozed alarm's snooze_until has passed.
- Uses a set (_triggered_this_minute) to prevent double-triggering an alarm
  within the same HH:MM window.
- Thread safety: a threading.Lock protects the _triggered_this_minute set and
  alarm state mutations performed by the scheduler. The GIL provides basic
  safety for CPython attribute reads/writes from other threads (CLI).
- All user-visible output uses constants from config.constants.
"""

from __future__ import annotations

import sys
import threading
import time
from datetime import datetime
from typing import TYPE_CHECKING

from config.constants import MSG_ALARM_RINGING, PROMPT, TIME_FORMAT

if TYPE_CHECKING:
    from alarm.manager import AlarmManager


class AlarmScheduler:
    """
    Background alarm scheduler.

    Parameters
    ----------
    manager : AlarmManager
        The shared in-memory alarm store.
    """

    def __init__(self, manager: "AlarmManager") -> None:
        self._manager = manager
        self._running: bool = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        # IDs of alarms already triggered in the current HH:MM window.
        self._triggered_this_minute: set[int] = set()
        self._last_minute: str | None = None

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Start the background scheduler thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._run,
            daemon=True,
            name="AlarmScheduler",
        )
        self._thread.start()

    def stop(self) -> None:
        """Signal the scheduler to stop and wait for the thread to exit."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3)
        self._thread = None

    def is_running(self) -> bool:
        """Return True if the scheduler thread is currently active."""
        return self._running and (
            self._thread is not None and self._thread.is_alive()
        )

    # ------------------------------------------------------------------
    # Internal loop
    # ------------------------------------------------------------------

    def _run(self) -> None:
        """Main loop executed in the background thread."""
        while self._running:
            now = datetime.now()
            self._check_tick(now)
            time.sleep(1)

    def _check_tick(self, now: datetime) -> None:
        """
        Evaluate all alarms for the given moment.

        Called by _run() on every tick.  Extracted as a separate method
        to allow deterministic unit testing without threading.

        Parameters
        ----------
        now : datetime
            The reference time for this evaluation.
        """
        current_minute = self._get_current_minute(now)

        # Reset the per-minute trigger set when the minute rolls over.
        with self._lock:
            if current_minute != self._last_minute:
                self._triggered_this_minute.clear()
                self._last_minute = current_minute

        # Evaluate all alarms — both IDLE (normal trigger) and SNOOZED
        # (snooze-expiry re-ring) are handled via Alarm.should_trigger().
        for alarm in self._manager.list_alarms():
            with self._lock:
                already_triggered = alarm.alarm_id in self._triggered_this_minute

            if not already_triggered and alarm.should_trigger(now):
                self._trigger_alarm(alarm)

    def _trigger_alarm(self, alarm) -> None:
        """
        Fire *alarm*: update its state, print the alert, and handle
        one-time alarm expiry.

        Parameters
        ----------
        alarm : Alarm
            The alarm instance to ring.
        """
        with self._lock:
            self._triggered_this_minute.add(alarm.alarm_id)

        alarm.set_ringing()

        # Print the alert banner.
        alert = MSG_ALARM_RINGING.format(
            id=alarm.alarm_id,
            label=alarm.label,
            time=alarm.time,
        )
        print(alert, flush=True)
        # Terminal bell for audio cue.
        print("\a", end="", flush=True)
        # Re-print the prompt so the user sees it below the alert.
        print(PROMPT, end="", flush=True)

        # One-time alarms are disabled after they ring so they never
        # trigger again without user intervention.
        if not alarm.repeat_days:
            alarm.disable()

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    @staticmethod
    def _get_current_minute(dt: datetime) -> str:
        """
        Return the HH:MM string for *dt*.

        Parameters
        ----------
        dt : datetime

        Returns
        -------
        str  e.g. "07:30"
        """
        return dt.strftime(TIME_FORMAT)

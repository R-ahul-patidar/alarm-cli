"""
test_scheduler.py
=================
Unit tests for AlarmScheduler (alarm/scheduler.py).

Coverage
--------
Phase 5  — TC-S01 to TC-S19
Phase 6  — TC-S20 to TC-S22  (snooze re-evaluation)

The scheduler's _check_tick() and _trigger_alarm() are tested directly
(no real threading) so tests are fast and deterministic. Thread
start/stop tests use short real sleeps guarded by timeouts.
"""

import threading
import time
import unittest
from datetime import datetime, timedelta
from io import StringIO
from unittest.mock import MagicMock, call, patch

from alarm.alarm import Alarm, AlarmState, AlarmStatus
from alarm.manager import AlarmManager
from alarm.scheduler import AlarmScheduler


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _dt(hour: int, minute: int, weekday_offset: int = 0) -> datetime:
    """
    Return a deterministic datetime for testing.

    2026-08-03 is a Monday (weekday 0).  weekday_offset shifts from there.
    """
    base = datetime(2026, 8, 3, 0, 0, 0)
    return (base + timedelta(days=weekday_offset)).replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )


def _make_scheduler() -> tuple[AlarmScheduler, AlarmManager]:
    mgr = AlarmManager()
    scheduler = AlarmScheduler(mgr)
    return scheduler, mgr


# ===========================================================================
# TC-S01 to TC-S03 — _get_current_minute
# ===========================================================================


class TestGetCurrentMinute(unittest.TestCase):
    """TC-S01 to TC-S03: _get_current_minute() tests."""

    def test_tc_s01_standard_time(self):
        """TC-S01: datetime at 07:30 returns '07:30'."""
        dt = _dt(7, 30)
        self.assertEqual(AlarmScheduler._get_current_minute(dt), "07:30")

    def test_tc_s02_midnight(self):
        """TC-S02: datetime at 00:00 returns '00:00'."""
        dt = _dt(0, 0)
        self.assertEqual(AlarmScheduler._get_current_minute(dt), "00:00")

    def test_tc_s03_last_minute_of_day(self):
        """TC-S03: datetime at 23:59 returns '23:59'."""
        dt = _dt(23, 59)
        self.assertEqual(AlarmScheduler._get_current_minute(dt), "23:59")


# ===========================================================================
# TC-S04 to TC-S07 — _trigger_alarm
# ===========================================================================


class TestTriggerAlarm(unittest.TestCase):
    """TC-S04 to TC-S07: _trigger_alarm() tests."""

    def _make_alarm_in_mgr(self, repeat_days=None):
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=repeat_days)
        return sched, alarm

    def test_tc_s04_alarm_transitions_to_ringing(self):
        """TC-S04: _trigger_alarm sets alarm state to RINGING."""
        sched, alarm = self._make_alarm_in_mgr(repeat_days=[0])
        with patch("sys.stdout", new_callable=StringIO):
            sched._trigger_alarm(alarm)
        self.assertTrue(alarm.is_ringing())

    def test_tc_s05_alarm_id_added_to_triggered_set(self):
        """TC-S05: _trigger_alarm adds alarm ID to _triggered_this_minute."""
        sched, alarm = self._make_alarm_in_mgr(repeat_days=[0])
        with patch("sys.stdout", new_callable=StringIO):
            sched._trigger_alarm(alarm)
        self.assertIn(alarm.alarm_id, sched._triggered_this_minute)

    def test_tc_s06_one_time_alarm_disabled_after_trigger(self):
        """TC-S06: One-time alarm (empty repeat_days) is disabled after trigger."""
        sched, alarm = self._make_alarm_in_mgr(repeat_days=[])  # one-time
        with patch("sys.stdout", new_callable=StringIO):
            sched._trigger_alarm(alarm)
        self.assertFalse(alarm.is_enabled())

    def test_tc_s07_repeat_alarm_stays_enabled_after_trigger(self):
        """TC-S07: Repeat alarm remains enabled after trigger."""
        sched, alarm = self._make_alarm_in_mgr(repeat_days=[0])
        with patch("sys.stdout", new_callable=StringIO):
            sched._trigger_alarm(alarm)
        self.assertTrue(alarm.is_enabled())


# ===========================================================================
# TC-S08 to TC-S10 — Trigger loop (_check_tick)
# ===========================================================================


class TestCheckTick(unittest.TestCase):
    """TC-S08 to TC-S10: _check_tick() trigger conditions."""

    def test_tc_s08_enabled_alarm_matching_time_and_day_triggered(self):
        """TC-S08: Enabled alarm with matching time and day is triggered."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])  # Monday
        now = _dt(7, 30, weekday_offset=0)               # Monday 07:30
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertTrue(alarm.is_ringing())

    def test_tc_s09_disabled_alarm_not_triggered(self):
        """TC-S09: Disabled alarm is never triggered."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0], status=AlarmStatus.DISABLED)
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertFalse(alarm.is_ringing())

    def test_tc_s10_already_triggered_this_minute_not_retriggered(self):
        """TC-S10: Alarm already in _triggered_this_minute is not re-triggered."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        sched._last_minute = "07:30"
        sched._triggered_this_minute.add(alarm.alarm_id)
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        # State must still be IDLE (not triggered again)
        self.assertFalse(alarm.is_ringing())


# ===========================================================================
# TC-S11 to TC-S12 — Multiple alarms at the same time
# ===========================================================================


class TestMultipleAlarms(unittest.TestCase):
    """TC-S11 to TC-S12: Multiple concurrent alarm triggers."""

    def test_tc_s11_two_enabled_alarms_at_same_time_both_triggered(self):
        """TC-S11: Two enabled alarms at the same time — both trigger."""
        sched, mgr = _make_scheduler()
        a1 = mgr.add_alarm("07:30", repeat_days=[0])
        a2 = mgr.add_alarm("07:30", repeat_days=[0])
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertTrue(a1.is_ringing())
        self.assertTrue(a2.is_ringing())

    def test_tc_s12_one_enabled_one_disabled_only_enabled_triggers(self):
        """TC-S12: One enabled + one disabled at same time — only enabled rings."""
        sched, mgr = _make_scheduler()
        a_enabled  = mgr.add_alarm("07:30", repeat_days=[0])
        a_disabled = mgr.add_alarm("07:30", repeat_days=[0], status=AlarmStatus.DISABLED)
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertTrue(a_enabled.is_ringing())
        self.assertFalse(a_disabled.is_ringing())


# ===========================================================================
# TC-S13 to TC-S14 — Minute boundary
# ===========================================================================


class TestMinuteBoundary(unittest.TestCase):
    """TC-S13 to TC-S14: _triggered_this_minute reset on minute change."""

    def test_tc_s13_new_minute_clears_triggered_set(self):
        """TC-S13: When minute changes, _triggered_this_minute is cleared."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        sched._last_minute = "07:29"
        sched._triggered_this_minute.add(alarm.alarm_id)

        # Tick at 07:30 — new minute
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)

        # Set was cleared at start of new minute, then alarm triggered
        self.assertIn(alarm.alarm_id, sched._triggered_this_minute)
        self.assertTrue(alarm.is_ringing())

    def test_tc_s14_same_minute_already_triggered_not_retriggered(self):
        """TC-S14: Same minute, already triggered — not triggered again."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        # Simulate already triggered this minute
        sched._last_minute = "07:30"
        sched._triggered_this_minute.add(alarm.alarm_id)

        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)

        self.assertFalse(alarm.is_ringing())


# ===========================================================================
# TC-S15 to TC-S16 — Thread lifecycle
# ===========================================================================


class TestThreadLifecycle(unittest.TestCase):
    """TC-S15 to TC-S16: start() and stop() tests."""

    def test_tc_s15_start_launches_daemon_thread(self):
        """TC-S15: start() launches a daemon thread."""
        sched, _ = _make_scheduler()
        sched.start()
        try:
            self.assertIsNotNone(sched._thread)
            self.assertTrue(sched._thread.daemon)
            self.assertTrue(sched._thread.is_alive())
        finally:
            sched.stop()

    def test_tc_s16_stop_terminates_thread(self):
        """TC-S16: stop() sets _running=False and thread exits."""
        sched, _ = _make_scheduler()
        sched.start()
        self.assertTrue(sched._running)
        sched.stop()
        # Allow a moment for the thread to finish.
        time.sleep(0.1)
        self.assertFalse(sched._running)


# ===========================================================================
# TC-S17 to TC-S19 — Scheduling day logic
# ===========================================================================


class TestSchedulingDayLogic(unittest.TestCase):
    """TC-S17 to TC-S19: Repeat day / time scheduling logic."""

    def test_tc_s17_alarm_for_today_at_past_time_not_triggered(self):
        """TC-S17: Alarm scheduled for today but time has passed — not triggered."""
        sched, mgr = _make_scheduler()
        # Alarm at 07:30 on Mondays
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        # Current time is 08:00 on Monday
        now = _dt(8, 0, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertFalse(alarm.is_ringing())

    def test_tc_s18_alarm_for_today_at_future_time_triggered_when_time_comes(self):
        """TC-S18: Alarm scheduled for today at the current minute — triggers."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertTrue(alarm.is_ringing())

    def test_tc_s19_alarm_with_repeat_excluding_today_not_triggered(self):
        """TC-S19: Alarm repeat_days excludes today — not triggered."""
        sched, mgr = _make_scheduler()
        # Alarm on Wednesdays (2) only; now is Monday (0)
        alarm = mgr.add_alarm("07:30", repeat_days=[2])
        now = _dt(7, 30, weekday_offset=0)  # Monday
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertFalse(alarm.is_ringing())


# ===========================================================================
# TC-S20 to TC-S22 — Snooze re-evaluation (Phase 6)
# ===========================================================================


class TestSnoozeReEvaluation(unittest.TestCase):
    """TC-S20 to TC-S22: Snoozed alarm re-trigger when snooze expires."""

    def test_tc_s20_snoozed_alarm_not_triggered_while_snooze_active(self):
        """TC-S20: Snoozed alarm is not triggered while snooze_until in future."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        alarm.set_ringing()
        alarm.snooze(5)
        # Current time is 07:31 — snooze expires at 07:35
        now = _dt(7, 31, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        # Alarm should remain SNOOZED (not ringing again)
        self.assertTrue(alarm.is_snoozed())

    def test_tc_s21_snoozed_alarm_retriggered_when_snooze_expires(self):
        """TC-S21: Snoozed alarm is re-triggered when snooze_until has passed."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        alarm.set_ringing()
        alarm.snooze(5)
        # Manually set snooze_until to 1 second in the past
        now_ref = _dt(7, 35, weekday_offset=0)
        alarm.snooze_until = now_ref - timedelta(seconds=1)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now_ref)
        self.assertTrue(alarm.is_ringing())

    def test_tc_s22_snoozed_alarm_retriggered_is_added_to_triggered_set(self):
        """TC-S22: Re-triggered snoozed alarm is added to _triggered_this_minute."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30", repeat_days=[0])
        alarm.set_ringing()
        alarm.snooze(5)
        now_ref = _dt(7, 35, weekday_offset=0)
        alarm.snooze_until = now_ref - timedelta(seconds=1)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now_ref)
        self.assertIn(alarm.alarm_id, sched._triggered_this_minute)


# ===========================================================================
# Additional edge cases
# ===========================================================================


class TestSchedulerEdgeCases(unittest.TestCase):
    """Additional boundary tests for AlarmScheduler."""

    def test_one_time_alarm_disabled_does_not_retrigger(self):
        """One-time alarm disabled after trigger never triggers again."""
        sched, mgr = _make_scheduler()
        alarm = mgr.add_alarm("07:30")  # one-time, no repeat
        now = _dt(7, 30, weekday_offset=0)
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        self.assertFalse(alarm.is_enabled())
        # New minute — should not trigger
        sched._last_minute = "07:29"  # force minute reset
        alarm.set_idle()  # reset state to simulate time passing
        with patch("sys.stdout", new_callable=StringIO):
            sched._check_tick(now)
        # Still disabled → should not ring
        self.assertFalse(alarm.is_ringing())

    def test_start_twice_does_not_create_two_threads(self):
        """Calling start() when already running is a no-op."""
        sched, _ = _make_scheduler()
        sched.start()
        first_thread = sched._thread
        sched.start()  # second call
        try:
            self.assertIs(sched._thread, first_thread)
        finally:
            sched.stop()

    def test_stop_without_start_is_safe(self):
        """Calling stop() before start() does not raise."""
        sched, _ = _make_scheduler()
        try:
            sched.stop()  # Should not raise
        except Exception as exc:
            self.fail(f"stop() raised unexpectedly: {exc}")

    def test_empty_manager_tick_does_nothing(self):
        """_check_tick with no alarms runs safely."""
        sched, _ = _make_scheduler()
        now = _dt(7, 30, weekday_offset=0)
        try:
            with patch("sys.stdout", new_callable=StringIO):
                sched._check_tick(now)
        except Exception as exc:
            self.fail(f"_check_tick raised: {exc}")


if __name__ == "__main__":
    unittest.main()

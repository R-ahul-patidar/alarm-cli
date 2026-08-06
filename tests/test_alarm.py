"""
test_alarm.py
=============
Unit tests for the Alarm model (alarm/alarm.py).

Coverage
--------
Phase 2  — TC-A01 to TC-A30
Phase 6  — TC-A31 to TC-A35  (added in Phase 6)
"""

import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from alarm.alarm import Alarm, AlarmState, AlarmStatus
from config.constants import (
    DAY_INT_TO_SHORT,
    DEFAULT_LABEL,
    REPEAT_ONCE,
    STATUS_DISABLED,
    STATUS_ENABLED,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_alarm(
    time: str = "07:30",
    label: str = None,
    repeat_days: list = None,
    status: AlarmStatus = None,
) -> Alarm:
    """Convenience factory for test alarms."""
    return Alarm(time=time, label=label, repeat_days=repeat_days, status=status)


def _dt(hour: int, minute: int, weekday_offset: int = 0) -> datetime:
    """
    Return a datetime with the given hour/minute.

    weekday_offset shifts from a fixed Monday (2026-08-03) so tests are
    deterministic regardless of when they are run.

    Monday = 0, Tuesday = 1, ... Sunday = 6
    """
    base_monday = datetime(2026, 8, 3, 0, 0, 0)  # This date is a Monday
    return (base_monday + timedelta(days=weekday_offset)).replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )


# ---------------------------------------------------------------------------
# TC-A01 to TC-A05 — Constructor / identity
# ---------------------------------------------------------------------------


class TestAlarmConstructor(unittest.TestCase):
    """TC-A01 to TC-A05: Alarm instantiation and defaults."""

    def test_tc_a01_defaults_when_only_time_provided(self):
        """TC-A01: Alarm created with only time uses correct defaults."""
        alarm = _make_alarm(time="07:30")
        self.assertEqual(alarm.time, "07:30")
        self.assertEqual(alarm.label, DEFAULT_LABEL)
        self.assertEqual(alarm.repeat_days, [])
        self.assertEqual(alarm.status, AlarmStatus.ENABLED)
        self.assertEqual(alarm.state, AlarmState.IDLE)
        self.assertIsNone(alarm.snooze_until)

    def test_tc_a02_label_stored_when_provided(self):
        """TC-A02: Custom label is stored correctly."""
        alarm = _make_alarm(label="Gym")
        self.assertEqual(alarm.label, "Gym")

    def test_tc_a03_repeat_days_stored_as_integers(self):
        """TC-A03: repeat_days list is stored as sorted integers."""
        alarm = _make_alarm(repeat_days=[4, 2, 0])
        self.assertEqual(alarm.repeat_days, [0, 2, 4])  # sorted

    def test_tc_a04_two_alarms_have_different_ids(self):
        """TC-A04: Two alarms created in the same session have unique IDs."""
        a1 = _make_alarm()
        a2 = _make_alarm()
        self.assertNotEqual(a1.alarm_id, a2.alarm_id)

    def test_tc_a05_alarm_id_is_positive_integer(self):
        """TC-A05: Alarm ID is a positive integer (>= 1)."""
        alarm = _make_alarm()
        self.assertIsInstance(alarm.alarm_id, int)
        self.assertGreaterEqual(alarm.alarm_id, 1)


# ---------------------------------------------------------------------------
# TC-A06 to TC-A09 — Status management
# ---------------------------------------------------------------------------


class TestAlarmStatus(unittest.TestCase):
    """TC-A06 to TC-A09: enable(), disable(), is_enabled()."""

    def test_tc_a06_enable_sets_status_enabled(self):
        """TC-A06: enable() sets status to ENABLED."""
        alarm = _make_alarm(status=AlarmStatus.DISABLED)
        alarm.enable()
        self.assertEqual(alarm.status, AlarmStatus.ENABLED)

    def test_tc_a07_disable_sets_status_disabled(self):
        """TC-A07: disable() sets status to DISABLED."""
        alarm = _make_alarm()
        alarm.disable()
        self.assertEqual(alarm.status, AlarmStatus.DISABLED)

    def test_tc_a08_is_enabled_returns_true_for_enabled_alarm(self):
        """TC-A08: is_enabled() returns True when status is ENABLED."""
        alarm = _make_alarm()  # default = ENABLED
        self.assertTrue(alarm.is_enabled())

    def test_tc_a09_is_enabled_returns_false_for_disabled_alarm(self):
        """TC-A09: is_enabled() returns False when status is DISABLED."""
        alarm = _make_alarm(status=AlarmStatus.DISABLED)
        self.assertFalse(alarm.is_enabled())


# ---------------------------------------------------------------------------
# TC-A10 to TC-A13 — State transitions
# ---------------------------------------------------------------------------


class TestAlarmState(unittest.TestCase):
    """TC-A10 to TC-A13: set_ringing(), set_idle(), snooze(), is_ringing()."""

    def test_tc_a10_set_ringing_transitions_to_ringing(self):
        """TC-A10: set_ringing() changes state to RINGING."""
        alarm = _make_alarm()
        alarm.set_ringing()
        self.assertEqual(alarm.state, AlarmState.RINGING)

    def test_tc_a11_is_ringing_returns_true_after_set_ringing(self):
        """TC-A11: is_ringing() returns True after set_ringing()."""
        alarm = _make_alarm()
        alarm.set_ringing()
        self.assertTrue(alarm.is_ringing())

    def test_tc_a12_set_idle_transitions_to_idle_and_clears_snooze(self):
        """TC-A12: set_idle() transitions to IDLE and clears snooze_until."""
        alarm = _make_alarm()
        alarm.snooze(5)
        self.assertEqual(alarm.state, AlarmState.SNOOZED)
        alarm.set_idle()
        self.assertEqual(alarm.state, AlarmState.IDLE)
        self.assertIsNone(alarm.snooze_until)

    def test_tc_a13_snooze_sets_snoozed_and_snooze_until(self):
        """TC-A13: snooze(5) sets SNOOZED state and snooze_until ≈ now + 5 min."""
        alarm = _make_alarm()
        alarm.set_ringing()
        before = datetime.now()
        alarm.snooze(5)
        after = datetime.now()

        self.assertEqual(alarm.state, AlarmState.SNOOZED)
        self.assertIsNotNone(alarm.snooze_until)
        expected_min = before + timedelta(minutes=5)
        expected_max = after + timedelta(minutes=5)
        self.assertGreaterEqual(alarm.snooze_until, expected_min)
        self.assertLessEqual(alarm.snooze_until, expected_max)


# ---------------------------------------------------------------------------
# TC-A14 to TC-A21 — should_trigger()
# ---------------------------------------------------------------------------


class TestAlarmShouldTrigger(unittest.TestCase):
    """TC-A14 to TC-A21: should_trigger() truth table."""

    # TC-A14: enabled + IDLE + matching time + matching day → True
    def test_tc_a14_triggers_when_all_conditions_met(self):
        """TC-A14: should_trigger() True when time matches, ENABLED, IDLE."""
        # Monday (weekday 0) at 07:30
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        now = _dt(7, 30, weekday_offset=0)  # Monday 07:30
        self.assertTrue(alarm.should_trigger(now))

    def test_tc_a15_does_not_trigger_when_disabled(self):
        """TC-A15: should_trigger() False when alarm is DISABLED."""
        alarm = _make_alarm(time="07:30", repeat_days=[0], status=AlarmStatus.DISABLED)
        now = _dt(7, 30, weekday_offset=0)
        self.assertFalse(alarm.should_trigger(now))

    def test_tc_a16_does_not_trigger_when_ringing(self):
        """TC-A16: should_trigger() False when alarm is already RINGING."""
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        alarm.set_ringing()
        now = _dt(7, 30, weekday_offset=0)
        self.assertFalse(alarm.should_trigger(now))

    def test_tc_a17_does_not_trigger_when_time_does_not_match(self):
        """TC-A17: should_trigger() False when current time != alarm time."""
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        now = _dt(8, 0, weekday_offset=0)  # 08:00, not 07:30
        self.assertFalse(alarm.should_trigger(now))

    def test_tc_a18_does_not_trigger_when_wrong_day(self):
        """TC-A18: should_trigger() False when today not in repeat_days."""
        # Alarm set for Monday (0) only, checking on Tuesday (1)
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        now = _dt(7, 30, weekday_offset=1)  # Tuesday 07:30
        self.assertFalse(alarm.should_trigger(now))

    def test_tc_a19_one_time_alarm_triggers_on_matching_time(self):
        """TC-A19: One-time alarm (empty repeat_days) triggers when time matches."""
        alarm = _make_alarm(time="07:30", repeat_days=[])
        now = _dt(7, 30, weekday_offset=0)
        self.assertTrue(alarm.should_trigger(now))

    def test_tc_a20_does_not_trigger_when_snooze_active(self):
        """TC-A20: should_trigger() False when snooze_until is in the future."""
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        alarm.set_ringing()
        alarm.snooze(5)
        # Check immediately after snoozing (snooze_until is ~5 min away)
        now = _dt(7, 30, weekday_offset=0)
        self.assertFalse(alarm.should_trigger(now))

    def test_tc_a21_triggers_when_snooze_has_expired(self):
        """TC-A21: should_trigger() True when snooze_until has passed.

        Crucially, this must be True even when the current clock time does NOT
        match the alarm's scheduled time (since the snooze delay shifts the
        re-ring time away from the original HH:MM).
        """
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        alarm.state = AlarmState.SNOOZED
        # Use 07:35 — five minutes AFTER the alarm time — to prove that
        # snooze expiry does not require a HH:MM match.
        trigger_time = _dt(7, 35, weekday_offset=0)
        alarm.snooze_until = trigger_time - timedelta(seconds=1)  # already passed
        self.assertTrue(alarm.should_trigger(trigger_time))


# ---------------------------------------------------------------------------
# TC-A22 to TC-A26 — get_next_occurrence()
# ---------------------------------------------------------------------------


class TestGetNextOccurrence(unittest.TestCase):
    """TC-A22 to TC-A26: next-occurrence calculation."""

    def test_tc_a22_one_time_alarm_before_time_returns_today(self):
        """TC-A22: One-time alarm before its time returns today's datetime."""
        alarm = _make_alarm(time="07:30")
        # Reference: Monday at 06:00 (before 07:30)
        ref = _dt(6, 0, weekday_offset=0)
        result = alarm.get_next_occurrence(ref)
        self.assertIsNotNone(result)
        self.assertEqual(result.hour, 7)
        self.assertEqual(result.minute, 30)
        self.assertEqual(result.date(), ref.date())

    def test_tc_a23_one_time_alarm_after_time_returns_none(self):
        """TC-A23: One-time alarm after its time returns None."""
        alarm = _make_alarm(time="07:30")
        # Reference: Monday at 08:00 (after 07:30)
        ref = _dt(8, 0, weekday_offset=0)
        result = alarm.get_next_occurrence(ref)
        self.assertIsNone(result)

    def test_tc_a24_repeat_alarm_returns_next_valid_day(self):
        """TC-A24: Repeat alarm skips today if passed, returns next valid day."""
        # Alarm on Wednesdays (weekday 2) at 07:30
        alarm = _make_alarm(time="07:30", repeat_days=[2])
        # Reference: Wednesday at 08:00 (alarm time has passed today)
        ref = _dt(8, 0, weekday_offset=2)  # Wednesday 08:00
        result = alarm.get_next_occurrence(ref)
        self.assertIsNotNone(result)
        self.assertEqual(result.weekday(), 2)          # next Wednesday
        self.assertGreater(result.date(), ref.date())  # not today

    def test_tc_a25_repeat_alarm_triggers_today_if_time_not_passed(self):
        """TC-A25: Repeat alarm returns today when time hasn't passed."""
        # Alarm on Mondays (0) at 07:30
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        # Reference: Monday at 06:00
        ref = _dt(6, 0, weekday_offset=0)
        result = alarm.get_next_occurrence(ref)
        self.assertIsNotNone(result)
        self.assertEqual(result.date(), ref.date())    # today
        self.assertEqual(result.weekday(), 0)           # Monday

    def test_tc_a26_repeat_alarm_rolls_to_next_week_if_today_passed(self):
        """TC-A26: Repeat alarm with only today as repeat day rolls to next week."""
        # Alarm on Mondays (0) at 07:30
        alarm = _make_alarm(time="07:30", repeat_days=[0])
        # Reference: Monday at 08:00 (alarm time has already passed)
        ref = _dt(8, 0, weekday_offset=0)
        result = alarm.get_next_occurrence(ref)
        self.assertIsNotNone(result)
        self.assertEqual(result.weekday(), 0)           # Monday
        self.assertGreater(result.date(), ref.date())   # next Monday, not today


# ---------------------------------------------------------------------------
# TC-A27 to TC-A30 — Display helpers
# ---------------------------------------------------------------------------


class TestAlarmDisplay(unittest.TestCase):
    """TC-A27 to TC-A30: to_display_dict(), repeat_display(), status_display()."""

    def test_tc_a27_to_display_dict_has_five_keys(self):
        """TC-A27: to_display_dict() returns all five expected keys."""
        alarm = _make_alarm()
        d = alarm.to_display_dict()
        self.assertEqual(set(d.keys()), {"ID", "Time", "Label", "Repeat", "Status"})

    def test_tc_a28_repeat_display_shows_short_codes(self):
        """TC-A28: Repeat days displayed as comma-separated short codes."""
        alarm = _make_alarm(repeat_days=[0, 2, 4])  # Mon, Wed, Fri
        self.assertEqual(alarm.repeat_display(), "Mon, Wed, Fri")

    def test_tc_a29_one_time_alarm_displays_once(self):
        """TC-A29: One-time alarm shows 'Once' for repeat."""
        alarm = _make_alarm(repeat_days=[])
        self.assertEqual(alarm.repeat_display(), REPEAT_ONCE)

    def test_tc_a30_status_display_matches_constants(self):
        """TC-A30: status_display() returns the strings from constants."""
        enabled_alarm = _make_alarm(status=AlarmStatus.ENABLED)
        self.assertEqual(enabled_alarm.status_display(), STATUS_ENABLED)

        disabled_alarm = _make_alarm(status=AlarmStatus.DISABLED)
        self.assertEqual(disabled_alarm.status_display(), STATUS_DISABLED)

    def test_all_day_codes_in_display(self):
        """All 7 day codes appear correctly when all days are set."""
        alarm = _make_alarm(repeat_days=[0, 1, 2, 3, 4, 5, 6])
        display = alarm.repeat_display()
        for code in DAY_INT_TO_SHORT.values():
            self.assertIn(code, display)


# ---------------------------------------------------------------------------
# Additional edge-case tests
# ---------------------------------------------------------------------------


class TestAlarmEdgeCases(unittest.TestCase):
    """Boundary and edge-case tests for the Alarm model."""

    def test_duplicate_repeat_days_are_deduplicated(self):
        """Duplicate entries in repeat_days are silently removed."""
        alarm = _make_alarm(repeat_days=[0, 0, 2, 2])
        self.assertEqual(alarm.repeat_days, [0, 2])

    def test_repr_contains_key_fields(self):
        """__repr__ includes alarm_id, time, label, and state."""
        alarm = _make_alarm(time="09:00", label="Test")
        r = repr(alarm)
        self.assertIn("09:00", r)
        self.assertIn("Test", r)
        self.assertIn("IDLE", r)

    def test_snooze_defaults_to_snooze_minutes_constant(self):
        """snooze() with no argument uses SNOOZE_MINUTES from constants."""
        from config.constants import SNOOZE_MINUTES
        alarm = _make_alarm()
        before = datetime.now()
        alarm.snooze()
        after = datetime.now()
        expected_min = before + timedelta(minutes=SNOOZE_MINUTES)
        expected_max = after + timedelta(minutes=SNOOZE_MINUTES)
        self.assertGreaterEqual(alarm.snooze_until, expected_min)
        self.assertLessEqual(alarm.snooze_until, expected_max)

    def test_set_idle_clears_ringing_state(self):
        """set_idle() returns a RINGING alarm to IDLE."""
        alarm = _make_alarm()
        alarm.set_ringing()
        self.assertTrue(alarm.is_ringing())
        alarm.set_idle()
        self.assertFalse(alarm.is_ringing())
        self.assertEqual(alarm.state, AlarmState.IDLE)

    def test_midnight_alarm_time(self):
        """Alarm at 00:00 (midnight) is handled correctly."""
        alarm = _make_alarm(time="00:00", repeat_days=[0])
        now = _dt(0, 0, weekday_offset=0)  # Monday midnight
        self.assertTrue(alarm.should_trigger(now))

    def test_last_minute_of_day_alarm(self):
        """Alarm at 23:59 is handled correctly."""
        alarm = _make_alarm(time="23:59", repeat_days=[0])
        now = _dt(23, 59, weekday_offset=0)  # Monday 23:59
        self.assertTrue(alarm.should_trigger(now))


if __name__ == "__main__":
    unittest.main()

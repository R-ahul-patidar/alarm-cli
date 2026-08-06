"""
test_manager.py
===============
Unit tests for AlarmManager (alarm/manager.py).

Coverage
--------
Phase 3  — TC-M01 to TC-M31
Phase 6  — TC-M32, TC-M33  (added in Phase 6)
"""

import unittest

from alarm.alarm import Alarm, AlarmState, AlarmStatus
from alarm.manager import AlarmManager
from config.constants import DEFAULT_LABEL


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fresh_manager() -> AlarmManager:
    """Return a new, empty AlarmManager for each test."""
    return AlarmManager()


def _populated_manager() -> tuple[AlarmManager, list[Alarm]]:
    """
    Return an AlarmManager pre-loaded with three alarms and the alarm list.

    Alarms
    ------
    0 : time="07:00", label="Morning", Mon/Wed/Fri, Enabled
    1 : time="12:00", label="Noon",    no repeat,   Enabled
    2 : time="22:00", label="Night",   Sat/Sun,     Disabled
    """
    mgr = _fresh_manager()
    a1 = mgr.add_alarm("07:00", label="Morning", repeat_days=[0, 2, 4])
    a2 = mgr.add_alarm("12:00", label="Noon")
    a3 = mgr.add_alarm(
        "22:00",
        label="Night",
        repeat_days=[5, 6],
        status=AlarmStatus.DISABLED,
    )
    return mgr, [a1, a2, a3]


# ===========================================================================
# TC-M01 to TC-M05 — add_alarm
# ===========================================================================


class TestAddAlarm(unittest.TestCase):
    """TC-M01 to TC-M05: add_alarm() tests."""

    def test_tc_m01_add_with_time_only_uses_defaults(self):
        """TC-M01: add_alarm with only time — stored with correct defaults."""
        mgr = _fresh_manager()
        alarm = mgr.add_alarm("08:00")

        self.assertEqual(alarm.time, "08:00")
        self.assertEqual(alarm.label, DEFAULT_LABEL)
        self.assertEqual(alarm.repeat_days, [])
        self.assertEqual(alarm.status, AlarmStatus.ENABLED)
        self.assertEqual(alarm.state, AlarmState.IDLE)
        self.assertIn(alarm.alarm_id, mgr.alarm_ids())

    def test_tc_m02_add_with_all_fields_stored_correctly(self):
        """TC-M02: add_alarm with all fields — all stored correctly."""
        mgr = _fresh_manager()
        alarm = mgr.add_alarm(
            "09:30",
            label="Workout",
            repeat_days=[0, 2, 4],
            status=AlarmStatus.DISABLED,
        )

        self.assertEqual(alarm.time, "09:30")
        self.assertEqual(alarm.label, "Workout")
        self.assertEqual(alarm.repeat_days, [0, 2, 4])
        self.assertEqual(alarm.status, AlarmStatus.DISABLED)

    def test_tc_m03_two_alarms_have_unique_ids(self):
        """TC-M03: Two add_alarm calls produce unique IDs."""
        mgr = _fresh_manager()
        a1 = mgr.add_alarm("07:00")
        a2 = mgr.add_alarm("08:00")
        self.assertNotEqual(a1.alarm_id, a2.alarm_id)

    def test_tc_m04_add_with_invalid_time_raises_value_error(self):
        """TC-M04: add_alarm with invalid time raises ValueError."""
        mgr = _fresh_manager()
        with self.assertRaises(ValueError):
            mgr.add_alarm("25:00")

    def test_tc_m04b_add_with_empty_time_raises_value_error(self):
        """TC-M04b: add_alarm with empty time raises ValueError."""
        mgr = _fresh_manager()
        with self.assertRaises(ValueError):
            mgr.add_alarm("")

    def test_tc_m05_add_alarm_returns_alarm_object(self):
        """TC-M05: add_alarm returns the newly created Alarm object."""
        mgr = _fresh_manager()
        result = mgr.add_alarm("10:00")
        self.assertIsInstance(result, Alarm)

    def test_add_alarm_is_retrievable_immediately(self):
        """Alarm is retrievable via get_alarm right after creation."""
        mgr = _fresh_manager()
        alarm = mgr.add_alarm("11:00")
        retrieved = mgr.get_alarm(alarm.alarm_id)
        self.assertIs(alarm, retrieved)


# ===========================================================================
# TC-M06 to TC-M12 — edit_alarm
# ===========================================================================


class TestEditAlarm(unittest.TestCase):
    """TC-M06 to TC-M12: edit_alarm() tests."""

    def setUp(self):
        self.mgr, self.alarms = _populated_manager()
        self.target = self.alarms[0]   # "07:00", Morning, Mon/Wed/Fri, Enabled
        self.alarm_id = self.target.alarm_id

    def test_tc_m06_edit_time_updates_only_time(self):
        """TC-M06: edit_alarm with new time — only time updated."""
        original_label = self.target.label
        original_repeat = list(self.target.repeat_days)

        updated = self.mgr.edit_alarm(self.alarm_id, time="08:30")

        self.assertEqual(updated.time, "08:30")
        self.assertEqual(updated.label, original_label)       # unchanged
        self.assertEqual(updated.repeat_days, original_repeat)  # unchanged

    def test_tc_m07_edit_label_updates_only_label(self):
        """TC-M07: edit_alarm with new label — only label updated."""
        original_time = self.target.time

        updated = self.mgr.edit_alarm(self.alarm_id, label="Gym Session")

        self.assertEqual(updated.label, "Gym Session")
        self.assertEqual(updated.time, original_time)  # unchanged

    def test_tc_m08_edit_repeat_days_updates_repeat_days(self):
        """TC-M08: edit_alarm with new repeat_days — repeat_days updated."""
        updated = self.mgr.edit_alarm(self.alarm_id, repeat_days=[1, 3])
        self.assertEqual(updated.repeat_days, [1, 3])

    def test_tc_m09_edit_status_updates_status(self):
        """TC-M09: edit_alarm with new status — status updated."""
        updated = self.mgr.edit_alarm(self.alarm_id, status=AlarmStatus.DISABLED)
        self.assertEqual(updated.status, AlarmStatus.DISABLED)

    def test_tc_m10_edit_with_all_none_leaves_alarm_unchanged(self):
        """TC-M10: edit_alarm with all None args — alarm completely unchanged."""
        original_time = self.target.time
        original_label = self.target.label
        original_repeat = list(self.target.repeat_days)
        original_status = self.target.status

        self.mgr.edit_alarm(self.alarm_id)  # all defaults = None

        self.assertEqual(self.target.time, original_time)
        self.assertEqual(self.target.label, original_label)
        self.assertEqual(self.target.repeat_days, original_repeat)
        self.assertEqual(self.target.status, original_status)

    def test_tc_m11_edit_with_invalid_time_raises_value_error(self):
        """TC-M11: edit_alarm with invalid time raises ValueError."""
        with self.assertRaises(ValueError):
            self.mgr.edit_alarm(self.alarm_id, time="99:99")

    def test_tc_m12_edit_nonexistent_id_raises_key_error(self):
        """TC-M12: edit_alarm with non-existent ID raises KeyError."""
        with self.assertRaises(KeyError):
            self.mgr.edit_alarm(999_999, time="08:00")

    def test_edit_alarm_returns_the_alarm_object(self):
        """edit_alarm returns the modified Alarm object."""
        result = self.mgr.edit_alarm(self.alarm_id, label="Updated")
        self.assertIsInstance(result, Alarm)
        self.assertIs(result, self.target)

    def test_edit_repeat_days_deduplicates(self):
        """edit_alarm deduplicates repeat_days like Alarm.__init__ does."""
        updated = self.mgr.edit_alarm(self.alarm_id, repeat_days=[0, 0, 2])
        self.assertEqual(updated.repeat_days, [0, 2])


# ===========================================================================
# TC-M13 to TC-M15 — delete_alarm
# ===========================================================================


class TestDeleteAlarm(unittest.TestCase):
    """TC-M13 to TC-M15: delete_alarm() tests."""

    def setUp(self):
        self.mgr, self.alarms = _populated_manager()

    def test_tc_m13_delete_removes_alarm_and_returns_it(self):
        """TC-M13: delete_alarm removes the alarm and returns the object."""
        target = self.alarms[0]
        alarm_id = target.alarm_id

        deleted = self.mgr.delete_alarm(alarm_id)

        self.assertIsInstance(deleted, Alarm)
        self.assertEqual(deleted.alarm_id, alarm_id)
        self.assertNotIn(alarm_id, self.mgr.alarm_ids())

    def test_tc_m14_deleted_alarm_not_retrievable(self):
        """TC-M14: get_alarm raises KeyError after deletion."""
        alarm_id = self.alarms[1].alarm_id
        self.mgr.delete_alarm(alarm_id)

        with self.assertRaises(KeyError):
            self.mgr.get_alarm(alarm_id)

    def test_tc_m15_delete_nonexistent_id_raises_key_error(self):
        """TC-M15: delete_alarm with non-existent ID raises KeyError."""
        with self.assertRaises(KeyError):
            self.mgr.delete_alarm(999_999)

    def test_delete_ringing_alarm_stops_it_before_removal(self):
        """Deleting a ringing alarm transitions it to IDLE first."""
        alarm = self.alarms[0]
        alarm.set_ringing()
        self.assertTrue(alarm.is_ringing())

        deleted = self.mgr.delete_alarm(alarm.alarm_id)

        # Alarm is returned in IDLE state
        self.assertEqual(deleted.state, AlarmState.IDLE)

    def test_delete_snoozed_alarm_stops_it_before_removal(self):
        """Deleting a snoozed alarm calls set_idle() before removal."""
        alarm = self.alarms[0]
        alarm.set_ringing()
        alarm.snooze(5)
        self.assertEqual(alarm.state, AlarmState.SNOOZED)

        deleted = self.mgr.delete_alarm(alarm.alarm_id)

        self.assertEqual(deleted.state, AlarmState.IDLE)
        self.assertIsNone(deleted.snooze_until)

    def test_delete_reduces_manager_count(self):
        """Manager count decreases by 1 after a successful delete."""
        before = len(self.mgr)
        self.mgr.delete_alarm(self.alarms[0].alarm_id)
        self.assertEqual(len(self.mgr), before - 1)


# ===========================================================================
# TC-M16 to TC-M17 — get_alarm
# ===========================================================================


class TestGetAlarm(unittest.TestCase):
    """TC-M16 to TC-M17: get_alarm() tests."""

    def setUp(self):
        self.mgr, self.alarms = _populated_manager()

    def test_tc_m16_get_existing_alarm_returns_correct_alarm(self):
        """TC-M16: get_alarm with valid ID returns the correct Alarm."""
        target = self.alarms[1]
        result = self.mgr.get_alarm(target.alarm_id)
        self.assertIs(result, target)

    def test_tc_m17_get_nonexistent_alarm_raises_key_error(self):
        """TC-M17: get_alarm with non-existent ID raises KeyError."""
        with self.assertRaises(KeyError):
            self.mgr.get_alarm(999_999)


# ===========================================================================
# TC-M18 to TC-M20 — list_alarms
# ===========================================================================


class TestListAlarms(unittest.TestCase):
    """TC-M18 to TC-M20: list_alarms() tests."""

    def test_tc_m18_empty_manager_returns_empty_list(self):
        """TC-M18: list_alarms on empty manager returns []."""
        mgr = _fresh_manager()
        result = mgr.list_alarms()
        self.assertEqual(result, [])

    def test_tc_m19_single_alarm_returns_list_with_one_item(self):
        """TC-M19: list_alarms with one alarm returns a one-element list."""
        mgr = _fresh_manager()
        alarm = mgr.add_alarm("07:00")
        result = mgr.list_alarms()
        self.assertEqual(len(result), 1)
        self.assertIs(result[0], alarm)

    def test_tc_m20_multiple_alarms_sorted_by_id(self):
        """TC-M20: list_alarms returns alarms sorted by ID (ascending)."""
        mgr, alarms = _populated_manager()
        result = mgr.list_alarms()
        ids = [a.alarm_id for a in result]
        self.assertEqual(ids, sorted(ids))

    def test_list_returns_all_alarms(self):
        """list_alarms includes every stored alarm."""
        mgr, alarms = _populated_manager()
        result = mgr.list_alarms()
        self.assertEqual(len(result), len(alarms))


# ===========================================================================
# TC-M21 to TC-M24 — enable_alarm / disable_alarm
# ===========================================================================


class TestEnableDisableAlarm(unittest.TestCase):
    """TC-M21 to TC-M24: enable_alarm() and disable_alarm() tests."""

    def setUp(self):
        self.mgr, self.alarms = _populated_manager()

    def test_tc_m21_enable_disabled_alarm(self):
        """TC-M21: enable_alarm on a disabled alarm sets status to ENABLED."""
        disabled = self.alarms[2]  # Night alarm, initially Disabled
        self.assertFalse(disabled.is_enabled())

        result = self.mgr.enable_alarm(disabled.alarm_id)

        self.assertTrue(result.is_enabled())
        self.assertEqual(result.status, AlarmStatus.ENABLED)

    def test_tc_m22_disable_enabled_alarm(self):
        """TC-M22: disable_alarm on an enabled alarm sets status to DISABLED."""
        enabled = self.alarms[0]  # Morning alarm, initially Enabled
        self.assertTrue(enabled.is_enabled())

        result = self.mgr.disable_alarm(enabled.alarm_id)

        self.assertFalse(result.is_enabled())
        self.assertEqual(result.status, AlarmStatus.DISABLED)

    def test_tc_m23_enable_nonexistent_alarm_raises_key_error(self):
        """TC-M23: enable_alarm with non-existent ID raises KeyError."""
        with self.assertRaises(KeyError):
            self.mgr.enable_alarm(999_999)

    def test_tc_m24_disable_nonexistent_alarm_raises_key_error(self):
        """TC-M24: disable_alarm with non-existent ID raises KeyError."""
        with self.assertRaises(KeyError):
            self.mgr.disable_alarm(999_999)

    def test_enable_already_enabled_alarm_stays_enabled(self):
        """enable_alarm on an already-enabled alarm is idempotent."""
        alarm = self.alarms[0]
        self.mgr.enable_alarm(alarm.alarm_id)
        self.assertTrue(alarm.is_enabled())

    def test_disable_already_disabled_alarm_stays_disabled(self):
        """disable_alarm on an already-disabled alarm is idempotent."""
        alarm = self.alarms[2]
        self.mgr.disable_alarm(alarm.alarm_id)
        self.assertFalse(alarm.is_enabled())


# ===========================================================================
# TC-M25 to TC-M27 — get_all_enabled
# ===========================================================================


class TestGetAllEnabled(unittest.TestCase):
    """TC-M25 to TC-M27: get_all_enabled() tests."""

    def test_tc_m25_mixed_returns_only_enabled(self):
        """TC-M25: Mix of enabled/disabled — only enabled returned."""
        mgr, alarms = _populated_manager()
        # alarms[0] = Enabled, alarms[1] = Enabled, alarms[2] = Disabled
        enabled = mgr.get_all_enabled()
        for alarm in enabled:
            self.assertTrue(alarm.is_enabled())
        # Disabled alarm must not appear
        disabled_ids = {a.alarm_id for a in alarms if not a.is_enabled()}
        returned_ids = {a.alarm_id for a in enabled}
        self.assertTrue(disabled_ids.isdisjoint(returned_ids))

    def test_tc_m26_all_disabled_returns_empty_list(self):
        """TC-M26: All disabled alarms — get_all_enabled returns []."""
        mgr = _fresh_manager()
        mgr.add_alarm("07:00", status=AlarmStatus.DISABLED)
        mgr.add_alarm("08:00", status=AlarmStatus.DISABLED)
        self.assertEqual(mgr.get_all_enabled(), [])

    def test_tc_m27_all_enabled_returns_all(self):
        """TC-M27: All enabled alarms — get_all_enabled returns all."""
        mgr = _fresh_manager()
        a1 = mgr.add_alarm("07:00")
        a2 = mgr.add_alarm("08:00")
        enabled = mgr.get_all_enabled()
        self.assertEqual(len(enabled), 2)
        ids = {a.alarm_id for a in enabled}
        self.assertIn(a1.alarm_id, ids)
        self.assertIn(a2.alarm_id, ids)

    def test_empty_manager_get_all_enabled_returns_empty(self):
        """get_all_enabled on empty manager returns []."""
        mgr = _fresh_manager()
        self.assertEqual(mgr.get_all_enabled(), [])


# ===========================================================================
# TC-M28 to TC-M29 — get_ringing_alarms
# ===========================================================================


class TestGetRingingAlarms(unittest.TestCase):
    """TC-M28 to TC-M29: get_ringing_alarms() tests."""

    def test_tc_m28_no_ringing_alarms_returns_empty_list(self):
        """TC-M28: No ringing alarms — get_ringing_alarms returns []."""
        mgr, _ = _populated_manager()
        self.assertEqual(mgr.get_ringing_alarms(), [])

    def test_tc_m29_one_ringing_alarm_returned(self):
        """TC-M29: One ringing alarm — returned in list."""
        mgr, alarms = _populated_manager()
        alarms[0].set_ringing()

        ringing = mgr.get_ringing_alarms()
        self.assertEqual(len(ringing), 1)
        self.assertIs(ringing[0], alarms[0])

    def test_multiple_ringing_alarms_all_returned(self):
        """Multiple ringing alarms are all returned."""
        mgr, alarms = _populated_manager()
        alarms[0].set_ringing()
        alarms[1].set_ringing()

        ringing = mgr.get_ringing_alarms()
        self.assertEqual(len(ringing), 2)


# ===========================================================================
# TC-M30 to TC-M31 — alarm_ids
# ===========================================================================


class TestAlarmIds(unittest.TestCase):
    """TC-M30 to TC-M31: alarm_ids() tests."""

    def test_tc_m30_returns_correct_list_of_ids(self):
        """TC-M30: alarm_ids returns the IDs of all stored alarms."""
        mgr, alarms = _populated_manager()
        expected_ids = sorted(a.alarm_id for a in alarms)
        self.assertEqual(mgr.alarm_ids(), expected_ids)

    def test_tc_m31_empty_manager_returns_empty_list(self):
        """TC-M31: alarm_ids on empty manager returns []."""
        mgr = _fresh_manager()
        self.assertEqual(mgr.alarm_ids(), [])

    def test_alarm_ids_is_sorted(self):
        """alarm_ids always returns IDs in ascending order."""
        mgr, alarms = _populated_manager()
        ids = mgr.alarm_ids()
        self.assertEqual(ids, sorted(ids))

    def test_alarm_ids_updates_after_delete(self):
        """alarm_ids reflects deletions immediately."""
        mgr, alarms = _populated_manager()
        target_id = alarms[0].alarm_id
        mgr.delete_alarm(target_id)
        self.assertNotIn(target_id, mgr.alarm_ids())


# ===========================================================================
# Additional edge-case / integration tests
# ===========================================================================


class TestAlarmManagerEdgeCases(unittest.TestCase):
    """Additional boundary and integration tests for AlarmManager."""

    def test_len_reflects_alarm_count(self):
        """len(manager) returns the correct alarm count."""
        mgr = _fresh_manager()
        self.assertEqual(len(mgr), 0)
        mgr.add_alarm("07:00")
        self.assertEqual(len(mgr), 1)
        mgr.add_alarm("08:00")
        self.assertEqual(len(mgr), 2)

    def test_repr_contains_count(self):
        """repr(manager) includes the alarm count."""
        mgr = _fresh_manager()
        mgr.add_alarm("07:00")
        self.assertIn("1", repr(mgr))

    def test_add_many_alarms_all_unique_ids(self):
        """Adding 10 alarms produces 10 unique IDs."""
        mgr = _fresh_manager()
        ids = [mgr.add_alarm(f"0{i}:00" if i < 10 else f"{i}:00").alarm_id
               for i in range(10)]
        self.assertEqual(len(set(ids)), 10)

    def test_edit_returns_same_object_reference(self):
        """edit_alarm returns the same object, not a copy."""
        mgr = _fresh_manager()
        alarm = mgr.add_alarm("07:00")
        result = mgr.edit_alarm(alarm.alarm_id, label="Updated")
        self.assertIs(result, alarm)

    def test_get_all_enabled_excludes_newly_disabled(self):
        """Disabling an alarm removes it from get_all_enabled results."""
        mgr = _fresh_manager()
        alarm = mgr.add_alarm("07:00")
        self.assertIn(alarm, mgr.get_all_enabled())
        mgr.disable_alarm(alarm.alarm_id)
        self.assertNotIn(alarm, mgr.get_all_enabled())

    def test_multiple_invalid_time_formats_all_raise(self):
        """Various invalid time strings all raise ValueError."""
        mgr = _fresh_manager()
        invalid_times = ["25:00", "12:65", "abc", "7pm", "", "  "]
        for t in invalid_times:
            with self.subTest(time=t):
                with self.assertRaises(ValueError):
                    mgr.add_alarm(t)


if __name__ == "__main__":
    unittest.main()

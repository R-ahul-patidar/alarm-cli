"""
test_validator.py
=================
Unit tests for:
  1. config/constants.py  — Phase 1 constants verification (TC-P01 to TC-P07).
  2. alarm/validator.py   — Phase 2 input validation (TC-V01 to TC-V27).
"""

import importlib
import unittest

from alarm.validator import validate_alarm_id, validate_repeat_days, validate_time


# ===========================================================================
# Phase 1 — Constants verification (TC-P01 to TC-P07)
# ===========================================================================


class TestConstantsPhase1(unittest.TestCase):
    """
    TC-P01 to TC-P07 — Phase 1 acceptance tests for config/constants.py.
    """

    def setUp(self):
        self.constants = importlib.import_module("config.constants")

    def test_tc_p01_all_constants_importable(self):
        """TC-P01: Every required constant exists in config.constants."""
        required = [
            "APP_NAME", "APP_VERSION", "TIME_FORMAT", "DEFAULT_LABEL",
            "DEFAULT_STATUS", "SNOOZE_MINUTES", "VALID_DAYS", "SHORT_DAYS",
            "DAY_MAP", "DAY_INT_TO_SHORT", "COMMANDS", "PROMPT",
            "TABLE_HEADERS", "STATUS_ENABLED", "STATUS_DISABLED",
            "MSG_NO_ALARMS", "MSG_ALARM_NOT_FOUND", "MSG_INVALID_TIME",
            "MSG_INVALID_DAY", "MSG_ALARM_NOT_RINGING", "MSG_ALARM_ADDED",
            "MSG_ALARM_UPDATED", "MSG_ALARM_DELETED", "MSG_ALARM_ENABLED",
            "MSG_ALARM_DISABLED", "MSG_ALARM_SNOOZED", "MSG_ALARM_STOPPED",
            "MSG_UNKNOWN_COMMAND", "MSG_GOODBYE", "MSG_WELCOME", "HELP_TEXT",
            "REPEAT_ONCE",
        ]
        for name in required:
            with self.subTest(constant=name):
                self.assertTrue(hasattr(self.constants, name))

    def test_tc_p02_valid_days_count(self):
        """TC-P02: VALID_DAYS must contain exactly 7 weekday strings."""
        self.assertEqual(len(self.constants.VALID_DAYS), 7)

    def test_tc_p03_short_days_count(self):
        """TC-P03: SHORT_DAYS must contain exactly 7 short-code strings."""
        self.assertEqual(len(self.constants.SHORT_DAYS), 7)

    def test_tc_p04_day_map_structure(self):
        """TC-P04: DAY_MAP must have 14 keys mapping to integers 0-6."""
        day_map = self.constants.DAY_MAP
        self.assertEqual(len(day_map), 14)
        for key, value in day_map.items():
            with self.subTest(key=key):
                self.assertIsInstance(value, int)
                self.assertGreaterEqual(value, 0)
                self.assertLessEqual(value, 6)
        expected_keys = {
            "monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday", "mon", "tue", "wed", "thu", "fri",
            "sat", "sun",
        }
        for key in expected_keys:
            with self.subTest(expected_key=key):
                self.assertIn(key, day_map)

    def test_tc_p05_snooze_minutes(self):
        """TC-P05: SNOOZE_MINUTES must be 5."""
        self.assertEqual(self.constants.SNOOZE_MINUTES, 5)

    def test_tc_p06_time_format(self):
        """TC-P06: TIME_FORMAT must be '%H:%M'."""
        self.assertEqual(self.constants.TIME_FORMAT, "%H:%M")

    def test_tc_p07_commands_completeness(self):
        """TC-P07: COMMANDS must contain all 10 required CLI commands."""
        required = {"add", "edit", "delete", "list", "enable", "disable",
                    "snooze", "stop", "help", "exit"}
        commands_set = set(self.constants.COMMANDS)
        for cmd in required:
            with self.subTest(command=cmd):
                self.assertIn(cmd, commands_set)
        self.assertEqual(len(self.constants.COMMANDS), 10)

    def test_day_int_to_short_structure(self):
        """DAY_INT_TO_SHORT must map integers 0-6 to 7 short-code strings."""
        d = self.constants.DAY_INT_TO_SHORT
        self.assertEqual(len(d), 7)
        for i in range(7):
            with self.subTest(day_int=i):
                self.assertIn(i, d)
                self.assertIsInstance(d[i], str)

    def test_table_headers_count(self):
        """TABLE_HEADERS must contain exactly 5 column names."""
        self.assertEqual(len(self.constants.TABLE_HEADERS), 5)
        expected = {"ID", "Time", "Label", "Repeat", "Status"}
        for h in expected:
            with self.subTest(header=h):
                self.assertIn(h, self.constants.TABLE_HEADERS)


# ===========================================================================
# Phase 2 — validate_time (TC-V01 to TC-V11)
# ===========================================================================


class TestValidateTime(unittest.TestCase):
    """TC-V01 to TC-V11: validate_time() comprehensive tests."""

    # --- Valid inputs -------------------------------------------------------

    def test_tc_v01_standard_time_valid(self):
        """TC-V01: '07:30' is valid."""
        ok, msg = validate_time("07:30")
        self.assertTrue(ok)
        self.assertEqual(msg, "")

    def test_tc_v02_midnight_valid(self):
        """TC-V02: '00:00' (midnight) is valid — edge case."""
        ok, msg = validate_time("00:00")
        self.assertTrue(ok)
        self.assertEqual(msg, "")

    def test_tc_v03_max_time_valid(self):
        """TC-V03: '23:59' (last minute of day) is valid — edge case."""
        ok, msg = validate_time("23:59")
        self.assertTrue(ok)
        self.assertEqual(msg, "")

    # --- Invalid inputs ------------------------------------------------------

    def test_tc_v04_empty_string_invalid(self):
        """TC-V04: Empty string is rejected."""
        ok, msg = validate_time("")
        self.assertFalse(ok)
        self.assertNotEqual(msg, "")

    def test_tc_v05_non_numeric_invalid(self):
        """TC-V05: 'abc' is rejected."""
        ok, _ = validate_time("abc")
        self.assertFalse(ok)

    def test_tc_v06_12_hour_format_invalid(self):
        """TC-V06: '7pm' is rejected (wrong format)."""
        ok, _ = validate_time("7pm")
        self.assertFalse(ok)

    def test_tc_v07_hour_out_of_range_invalid(self):
        """TC-V07: '25:00' is rejected (hour > 23)."""
        ok, _ = validate_time("25:00")
        self.assertFalse(ok)

    def test_tc_v08_minute_out_of_range_invalid(self):
        """TC-V08: '12:65' is rejected (minute > 59)."""
        ok, _ = validate_time("12:65")
        self.assertFalse(ok)

    def test_tc_v09_single_digit_hour_invalid(self):
        """TC-V09: '1:30' is rejected (missing leading zero)."""
        ok, _ = validate_time("1:30")
        self.assertFalse(ok)

    def test_tc_v10_single_digit_minute_invalid(self):
        """TC-V10: '12:3' is rejected (minute not zero-padded)."""
        ok, _ = validate_time("12:3")
        self.assertFalse(ok)

    def test_tc_v11_negative_hour_invalid(self):
        """TC-V11: '-1:00' is rejected (negative value)."""
        ok, _ = validate_time("-1:00")
        self.assertFalse(ok)

    def test_whitespace_only_invalid(self):
        """Whitespace-only input is rejected."""
        ok, _ = validate_time("   ")
        self.assertFalse(ok)

    def test_leading_trailing_whitespace_stripped(self):
        """Leading/trailing whitespace is stripped before validation."""
        ok, msg = validate_time("  07:30  ")
        self.assertTrue(ok)
        self.assertEqual(msg, "")

    def test_max_hour_valid(self):
        """Hour 23 is the maximum valid hour."""
        ok, _ = validate_time("23:00")
        self.assertTrue(ok)

    def test_max_hour_plus_one_invalid(self):
        """Hour 24 is invalid."""
        ok, _ = validate_time("24:00")
        self.assertFalse(ok)


# ===========================================================================
# Phase 2 — validate_alarm_id (TC-V12 to TC-V17)
# ===========================================================================


class TestValidateAlarmId(unittest.TestCase):
    """TC-V12 to TC-V17: validate_alarm_id() comprehensive tests."""

    def test_tc_v12_valid_id_in_list(self):
        """TC-V12: '1' with existing IDs [1, 2, 3] is valid."""
        ok, msg = validate_alarm_id("1", [1, 2, 3])
        self.assertTrue(ok)
        self.assertEqual(msg, "")

    def test_tc_v13_id_not_in_list_invalid(self):
        """TC-V13: '5' with IDs [1, 2, 3] is invalid (not found)."""
        ok, msg = validate_alarm_id("5", [1, 2, 3])
        self.assertFalse(ok)
        self.assertNotEqual(msg, "")

    def test_tc_v14_non_integer_string_invalid(self):
        """TC-V14: 'abc' is rejected (not an integer)."""
        ok, _ = validate_alarm_id("abc", [1])
        self.assertFalse(ok)

    def test_tc_v15_negative_integer_invalid(self):
        """TC-V15: '-1' is rejected (negative integer)."""
        ok, _ = validate_alarm_id("-1", [1])
        self.assertFalse(ok)

    def test_tc_v16_empty_string_invalid(self):
        """TC-V16: Empty string is rejected."""
        ok, _ = validate_alarm_id("", [1])
        self.assertFalse(ok)

    def test_tc_v17_zero_invalid(self):
        """TC-V17: '0' is rejected (no alarm can have ID 0)."""
        ok, _ = validate_alarm_id("0", [1])
        self.assertFalse(ok)

    def test_valid_id_with_single_element_list(self):
        """Valid ID when list has a single element."""
        ok, _ = validate_alarm_id("42", [42])
        self.assertTrue(ok)

    def test_float_string_invalid(self):
        """Float string like '1.5' is rejected."""
        ok, _ = validate_alarm_id("1.5", [1])
        self.assertFalse(ok)

    def test_whitespace_around_id_valid(self):
        """Leading/trailing whitespace stripped before check."""
        ok, _ = validate_alarm_id("  2  ", [2])
        self.assertTrue(ok)

    def test_empty_existing_ids_invalid(self):
        """Valid integer with empty ID list is rejected (not found)."""
        ok, _ = validate_alarm_id("1", [])
        self.assertFalse(ok)


# ===========================================================================
# Phase 2 — validate_repeat_days (TC-V18 to TC-V27)
# ===========================================================================


class TestValidateRepeatDays(unittest.TestCase):
    """TC-V18 to TC-V27: validate_repeat_days() comprehensive tests."""

    def test_tc_v18_short_code_mon_valid(self):
        """TC-V18: ['Mon'] is valid, returns [0]."""
        ok, msg, days = validate_repeat_days(["Mon"])
        self.assertTrue(ok)
        self.assertEqual(msg, "")
        self.assertEqual(days, [0])

    def test_tc_v19_full_name_monday_valid(self):
        """TC-V19: ['Monday'] is valid, returns [0]."""
        ok, _, days = validate_repeat_days(["Monday"])
        self.assertTrue(ok)
        self.assertEqual(days, [0])

    def test_tc_v20_case_insensitive_valid(self):
        """TC-V20: 'mon' (lowercase) is valid, returns [0]."""
        ok, _, days = validate_repeat_days(["mon"])
        self.assertTrue(ok)
        self.assertEqual(days, [0])

    def test_tc_v21_multiple_days_valid(self):
        """TC-V21: ['Mon', 'Wed', 'Fri'] is valid, returns [0, 2, 4]."""
        ok, _, days = validate_repeat_days(["Mon", "Wed", "Fri"])
        self.assertTrue(ok)
        self.assertEqual(days, [0, 2, 4])

    def test_tc_v22_weekend_days_valid(self):
        """TC-V22: ['Sat', 'Sun'] is valid, returns [5, 6]."""
        ok, _, days = validate_repeat_days(["Sat", "Sun"])
        self.assertTrue(ok)
        self.assertEqual(days, [5, 6])

    def test_tc_v23_empty_list_valid_one_time(self):
        """TC-V23: [] is valid (one-time alarm), returns []."""
        ok, msg, days = validate_repeat_days([])
        self.assertTrue(ok)
        self.assertEqual(msg, "")
        self.assertEqual(days, [])

    def test_tc_v24_invalid_day_funday_rejected(self):
        """TC-V24: ['Funday'] is rejected."""
        ok, msg, days = validate_repeat_days(["Funday"])
        self.assertFalse(ok)
        self.assertNotEqual(msg, "")
        self.assertEqual(days, [])

    def test_tc_v25_numeric_string_rejected(self):
        """TC-V25: ['123'] is rejected."""
        ok, _, days = validate_repeat_days(["123"])
        self.assertFalse(ok)
        self.assertEqual(days, [])

    def test_tc_v26_mixed_valid_invalid_rejected(self):
        """TC-V26: ['Mon', 'Funday'] is rejected — one bad entry fails all."""
        ok, _, days = validate_repeat_days(["Mon", "Funday"])
        self.assertFalse(ok)
        self.assertEqual(days, [])

    def test_tc_v27_duplicates_removed(self):
        """TC-V27: Duplicate entries are deduplicated silently."""
        ok, _, days = validate_repeat_days(["Mon", "Mon"])
        self.assertTrue(ok)
        self.assertEqual(days, [0])  # deduped

    def test_all_seven_days_valid(self):
        """All seven full-name days in one list is valid."""
        all_days = ["Monday", "Tuesday", "Wednesday", "Thursday",
                    "Friday", "Saturday", "Sunday"]
        ok, _, days = validate_repeat_days(all_days)
        self.assertTrue(ok)
        self.assertEqual(days, [0, 1, 2, 3, 4, 5, 6])

    def test_all_seven_short_codes_valid(self):
        """All seven short codes in one list is valid."""
        all_short = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        ok, _, days = validate_repeat_days(all_short)
        self.assertTrue(ok)
        self.assertEqual(days, [0, 1, 2, 3, 4, 5, 6])

    def test_mixed_full_and_short_valid(self):
        """Mixing full names and short codes in the same list is valid."""
        ok, _, days = validate_repeat_days(["Monday", "Wed", "fri"])
        self.assertTrue(ok)
        self.assertIn(0, days)   # Monday
        self.assertIn(2, days)   # Wednesday
        self.assertIn(4, days)   # Friday

    def test_result_is_always_sorted(self):
        """Result list is always in ascending order regardless of input order."""
        ok, _, days = validate_repeat_days(["Sun", "Mon", "Fri"])
        self.assertTrue(ok)
        self.assertEqual(days, sorted(days))

    def test_error_message_contains_invalid_day(self):
        """Error message identifies the specific invalid day string."""
        _, msg, _ = validate_repeat_days(["Blursday"])
        self.assertIn("Blursday", msg)


if __name__ == "__main__":
    unittest.main()

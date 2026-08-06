"""
test_cli.py
===========
Unit tests for CLIInterface (cli/interface.py).

Coverage
--------
Phase 4  — TC-C01 to TC-C29
Phase 6  — TC-C30 to TC-C34  (snooze/stop fully wired)

All tests mock builtins.input and capture sys.stdout so no real I/O occurs.
"""

import unittest
from io import StringIO
from unittest.mock import MagicMock, call, patch

from alarm.alarm import AlarmState, AlarmStatus
from alarm.manager import AlarmManager
from cli.interface import CLIInterface
from config.constants import (
    DEFAULT_LABEL,
    MSG_ALARM_ADDED,
    MSG_ALARM_DELETED,
    MSG_ALARM_DISABLED,
    MSG_ALARM_ENABLED,
    MSG_ALARM_NOT_RINGING,
    MSG_ALARM_SNOOZED,
    MSG_ALARM_STOPPED,
    MSG_ALARM_UPDATED,
    MSG_GOODBYE,
    MSG_NO_ALARMS,
    MSG_UNKNOWN_COMMAND,
    SNOOZE_MINUTES,
)


# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------


def _make_cli(alarms=None):
    """
    Return a (CLIInterface, AlarmManager) pair.

    If *alarms* is provided it is a list of (time, label, repeat_days, status)
    tuples that are pre-loaded into the manager.
    """
    mgr = AlarmManager()
    if alarms:
        for t, lbl, rpt, sts in alarms:
            mgr.add_alarm(t, label=lbl, repeat_days=rpt, status=sts)
    cli = CLIInterface(mgr)
    return cli, mgr


def run_handler(handler, inputs):
    """
    Call *handler* with mocked input() providing *inputs* in sequence.

    Returns
    -------
    str  — everything printed to stdout during the call.
    """
    with patch("builtins.input", side_effect=inputs), \
         patch("sys.stdout", new_callable=StringIO) as mock_out:
        handler()
        return mock_out.getvalue()


# ===========================================================================
# TC-C01 to TC-C06 — handle_add
# ===========================================================================


class TestHandleAdd(unittest.TestCase):
    """TC-C01 to TC-C06: handle_add() tests."""

    def test_tc_c01_valid_inputs_creates_alarm(self):
        """TC-C01: Valid time and label — alarm created, success message shown."""
        cli, mgr = _make_cli()
        # inputs: time, label, repeat (empty = one-time)
        out = run_handler(cli.handle_add, ["07:30", "Gym", ""])
        self.assertEqual(len(mgr.alarm_ids()), 1)
        alarm = mgr.list_alarms()[0]
        self.assertEqual(alarm.time, "07:30")
        self.assertEqual(alarm.label, "Gym")
        self.assertIn("added", out.lower())

    def test_tc_c02_invalid_time_then_valid_reprompts(self):
        """TC-C02: Invalid time on first attempt, valid on second — re-prompts."""
        cli, mgr = _make_cli()
        # First time invalid, second valid
        out = run_handler(cli.handle_add, ["25:00", "07:30", "Morning", ""])
        alarm = mgr.list_alarms()[0]
        self.assertEqual(alarm.time, "07:30")
        self.assertIn("Invalid", out)

    def test_tc_c03_empty_label_uses_default(self):
        """TC-C03: Empty label — DEFAULT_LABEL used."""
        cli, mgr = _make_cli()
        run_handler(cli.handle_add, ["08:00", "", ""])
        alarm = mgr.list_alarms()[0]
        self.assertEqual(alarm.label, DEFAULT_LABEL)

    def test_tc_c04_valid_repeat_days_passed_to_manager(self):
        """TC-C04: Valid repeat days — parsed and stored correctly."""
        cli, mgr = _make_cli()
        run_handler(cli.handle_add, ["09:00", "Work", "Mon, Wed, Fri"])
        alarm = mgr.list_alarms()[0]
        self.assertEqual(alarm.repeat_days, [0, 2, 4])

    def test_tc_c05_invalid_repeat_days_reprompts(self):
        """TC-C05: Invalid repeat days — error shown, re-prompted."""
        cli, mgr = _make_cli()
        # First repeat invalid, second empty (one-time)
        out = run_handler(cli.handle_add, ["10:00", "Test", "Funday", ""])
        self.assertIn("valid", out.lower())
        alarm = mgr.list_alarms()[0]
        self.assertEqual(alarm.repeat_days, [])

    def test_tc_c06_no_repeat_days_creates_one_time_alarm(self):
        """TC-C06: No repeat days (Enter) — one-time alarm created."""
        cli, mgr = _make_cli()
        run_handler(cli.handle_add, ["07:00", "Once", ""])
        alarm = mgr.list_alarms()[0]
        self.assertEqual(alarm.repeat_days, [])


# ===========================================================================
# TC-C07 to TC-C09 — handle_edit
# ===========================================================================


class TestHandleEdit(unittest.TestCase):
    """TC-C07 to TC-C09: handle_edit() tests."""

    def _setup_alarm(self):
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30", label="Old", repeat_days=[0])
        return cli, mgr, alarm

    def test_tc_c07_valid_id_all_fields_changed(self):
        """TC-C07: Valid ID, all fields changed — manager.edit_alarm called."""
        cli, mgr, alarm = self._setup_alarm()
        alarm_id = str(alarm.alarm_id)
        # inputs: id, new_time, new_label, new_repeat, status (keep)
        out = run_handler(
            cli.handle_edit,
            [alarm_id, "08:00", "New", "Tue, Thu", ""],
        )
        updated = mgr.get_alarm(alarm.alarm_id)
        self.assertEqual(updated.time, "08:00")
        self.assertEqual(updated.label, "New")
        self.assertEqual(updated.repeat_days, [1, 3])
        self.assertIn("updated", out.lower())

    def test_tc_c08_invalid_id_shows_error(self):
        """TC-C08: Invalid alarm ID — error shown, no edit performed."""
        cli, mgr = _make_cli()
        out = run_handler(cli.handle_edit, ["999"])
        self.assertIn("not found", out.lower())

    def test_tc_c09_all_fields_kept_with_enter(self):
        """TC-C09: All fields kept (Enter) — alarm values unchanged."""
        cli, mgr, alarm = self._setup_alarm()
        alarm_id = str(alarm.alarm_id)
        original_time = alarm.time
        original_label = alarm.label
        # inputs: id, keep time, keep label, keep repeat, keep status
        run_handler(cli.handle_edit, [alarm_id, "", "", "", ""])
        self.assertEqual(alarm.time, original_time)
        self.assertEqual(alarm.label, original_label)


# ===========================================================================
# TC-C10 to TC-C12 — handle_delete
# ===========================================================================


class TestHandleDelete(unittest.TestCase):
    """TC-C10 to TC-C12: handle_delete() tests."""

    def _setup_alarm(self):
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        return cli, mgr, alarm

    def test_tc_c10_valid_id_confirmed_deletes_alarm(self):
        """TC-C10: Valid ID confirmed with 'y' — alarm deleted."""
        cli, mgr, alarm = self._setup_alarm()
        alarm_id = str(alarm.alarm_id)
        out = run_handler(cli.handle_delete, [alarm_id, "y"])
        self.assertEqual(len(mgr.alarm_ids()), 0)
        self.assertIn("deleted", out.lower())

    def test_tc_c11_valid_id_declined_alarm_kept(self):
        """TC-C11: Valid ID declined with 'n' — alarm NOT deleted."""
        cli, mgr, alarm = self._setup_alarm()
        alarm_id = str(alarm.alarm_id)
        run_handler(cli.handle_delete, [alarm_id, "n"])
        self.assertEqual(len(mgr.alarm_ids()), 1)

    def test_tc_c12_invalid_id_shows_error(self):
        """TC-C12: Invalid alarm ID — error shown."""
        cli, mgr = _make_cli()
        out = run_handler(cli.handle_delete, ["999"])
        self.assertIn("not found", out.lower())


# ===========================================================================
# TC-C13 to TC-C14 — handle_list
# ===========================================================================


class TestHandleList(unittest.TestCase):
    """TC-C13 to TC-C14: handle_list() tests."""

    def test_tc_c13_empty_manager_prints_no_alarms_message(self):
        """TC-C13: Empty manager — MSG_NO_ALARMS printed."""
        cli, mgr = _make_cli()
        out = run_handler(cli.handle_list, [])
        self.assertIn("No alarms configured", out)

    def test_tc_c14_two_alarms_prints_table(self):
        """TC-C14: Two alarms — table with correct data printed."""
        cli, mgr = _make_cli()
        mgr.add_alarm("07:30", label="Morning")
        mgr.add_alarm("22:00", label="Night")
        out = run_handler(cli.handle_list, [])
        self.assertIn("07:30", out)
        self.assertIn("Morning", out)
        self.assertIn("22:00", out)
        self.assertIn("Night", out)
        # Table borders present
        self.assertIn("+", out)
        self.assertIn("|", out)


# ===========================================================================
# TC-C15 to TC-C18 — handle_enable / handle_disable
# ===========================================================================


class TestHandleEnableDisable(unittest.TestCase):
    """TC-C15 to TC-C18: handle_enable() and handle_disable() tests."""

    def _setup(self):
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30", status=AlarmStatus.DISABLED)
        return cli, mgr, alarm

    def test_tc_c15_enable_valid_id_changes_status(self):
        """TC-C15: Valid ID — alarm enabled, success message printed."""
        cli, mgr, alarm = self._setup()
        out = run_handler(cli.handle_enable, [str(alarm.alarm_id)])
        self.assertTrue(alarm.is_enabled())
        self.assertIn("enabled", out.lower())

    def test_tc_c16_enable_invalid_id_shows_error(self):
        """TC-C16: Invalid ID for enable — error shown."""
        cli, _ = _make_cli()
        out = run_handler(cli.handle_enable, ["999"])
        self.assertIn("not found", out.lower())

    def test_tc_c17_disable_valid_id_changes_status(self):
        """TC-C17: Valid ID — alarm disabled, success message printed."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")  # enabled by default
        out = run_handler(cli.handle_disable, [str(alarm.alarm_id)])
        self.assertFalse(alarm.is_enabled())
        self.assertIn("disabled", out.lower())

    def test_tc_c18_disable_invalid_id_shows_error(self):
        """TC-C18: Invalid ID for disable — error shown."""
        cli, _ = _make_cli()
        out = run_handler(cli.handle_disable, ["999"])
        self.assertIn("not found", out.lower())


# ===========================================================================
# TC-C19 to TC-C21 — handle_snooze (Phase 4 wired / Phase 6 verified)
# ===========================================================================


class TestHandleSnooze(unittest.TestCase):
    """TC-C19 to TC-C21 / TC-C30 to TC-C31: handle_snooze() tests."""

    def test_tc_c19_ringing_alarm_snoozed(self):
        """TC-C19/TC-C30: Ringing alarm — snoozed, success message shown."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        alarm.set_ringing()
        out = run_handler(cli.handle_snooze, [str(alarm.alarm_id)])
        self.assertTrue(alarm.is_snoozed())
        self.assertIsNotNone(alarm.snooze_until)
        self.assertIn(str(SNOOZE_MINUTES), out)

    def test_tc_c20_non_ringing_alarm_shows_error(self):
        """TC-C20/TC-C31: Non-ringing alarm — error message shown."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")  # IDLE, not ringing
        out = run_handler(cli.handle_snooze, [str(alarm.alarm_id)])
        self.assertIn("not currently ringing", out.lower())
        # Alarm state must not change
        self.assertEqual(alarm.state, AlarmState.IDLE)

    def test_tc_c21_invalid_id_shows_error(self):
        """TC-C21: Invalid alarm ID — error shown."""
        cli, _ = _make_cli()
        out = run_handler(cli.handle_snooze, ["999"])
        self.assertIn("not found", out.lower())


# ===========================================================================
# TC-C22 to TC-C24 — handle_stop (Phase 4 wired / Phase 6 verified)
# ===========================================================================


class TestHandleStop(unittest.TestCase):
    """TC-C22 to TC-C24 / TC-C32 to TC-C33: handle_stop() tests."""

    def test_tc_c22_ringing_alarm_stopped(self):
        """TC-C22/TC-C32: Ringing alarm — stopped, success message shown."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        alarm.set_ringing()
        out = run_handler(cli.handle_stop, [str(alarm.alarm_id)])
        self.assertEqual(alarm.state, AlarmState.IDLE)
        self.assertIn("stopped", out.lower())

    def test_tc_c23_non_ringing_alarm_shows_error(self):
        """TC-C23/TC-C33: Non-ringing alarm — error message shown."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        out = run_handler(cli.handle_stop, [str(alarm.alarm_id)])
        self.assertIn("not currently ringing", out.lower())
        self.assertEqual(alarm.state, AlarmState.IDLE)

    def test_tc_c24_invalid_id_shows_error(self):
        """TC-C24: Invalid alarm ID — error shown."""
        cli, _ = _make_cli()
        out = run_handler(cli.handle_stop, ["999"])
        self.assertIn("not found", out.lower())


# ===========================================================================
# TC-C25 — handle_help
# ===========================================================================


class TestHandleHelp(unittest.TestCase):
    """TC-C25: handle_help() tests."""

    def test_tc_c25_all_commands_listed(self):
        """TC-C25: All 10 commands appear in help output."""
        cli, _ = _make_cli()
        out = run_handler(cli.handle_help, [])
        for cmd in ["add", "edit", "delete", "list", "enable", "disable",
                    "snooze", "stop", "help", "exit"]:
            with self.subTest(command=cmd):
                self.assertIn(cmd, out)


# ===========================================================================
# TC-C26 to TC-C27 — dispatch
# ===========================================================================


class TestDispatch(unittest.TestCase):
    """TC-C26 to TC-C27: dispatch() tests."""

    def test_tc_c26_unknown_command_prints_message(self):
        """TC-C26: Unknown command — 'Unknown command' message printed."""
        cli, _ = _make_cli()
        with patch("sys.stdout", new_callable=StringIO) as out:
            cli.dispatch("foobar")
            self.assertIn("Unknown command", out.getvalue())
            self.assertIn("foobar", out.getvalue())

    def test_tc_c27_all_valid_commands_route_to_handlers(self):
        """TC-C27: All 10 valid commands dispatch without AttributeError."""
        cli, mgr = _make_cli()
        mgr.add_alarm("07:30")
        alarm = mgr.list_alarms()[0]
        alarm_id = str(alarm.alarm_id)

        # Patch all handlers to no-ops so we just test routing
        with patch.object(cli, "handle_add"), \
             patch.object(cli, "handle_edit"), \
             patch.object(cli, "handle_delete"), \
             patch.object(cli, "handle_list"), \
             patch.object(cli, "handle_enable"), \
             patch.object(cli, "handle_disable"), \
             patch.object(cli, "handle_snooze"), \
             patch.object(cli, "handle_stop"), \
             patch.object(cli, "handle_help"), \
             patch.object(cli, "handle_exit"):
            for cmd in ["add", "edit", "delete", "list", "enable",
                        "disable", "snooze", "stop", "help", "exit"]:
                with self.subTest(command=cmd):
                    # Should not raise
                    cli.dispatch(cmd)


# ===========================================================================
# TC-C28 to TC-C29 — run() / handle_exit / KeyboardInterrupt
# ===========================================================================


class TestRunLoop(unittest.TestCase):
    """TC-C28 to TC-C29: run() loop termination tests."""

    def test_tc_c28_exit_command_terminates_loop(self):
        """TC-C28: 'exit' command terminates the main loop."""
        cli, _ = _make_cli()
        with patch("builtins.input", side_effect=["exit"]), \
             patch("sys.stdout", new_callable=StringIO) as out:
            cli.run()
        self.assertIn(cli._exit_requested, [True])
        self.assertIn("Goodbye", out.getvalue())

    def test_tc_c29_keyboard_interrupt_terminates_cleanly(self):
        """TC-C29: KeyboardInterrupt prints exit message and terminates."""
        cli, _ = _make_cli()
        with patch("builtins.input", side_effect=KeyboardInterrupt), \
             patch("sys.stdout", new_callable=StringIO) as out:
            cli.run()
        self.assertTrue(cli._exit_requested)
        self.assertIn("Interrupted", out.getvalue())


# ===========================================================================
# TC-C34 — handle_delete stops ringing alarm (Phase 6)
# ===========================================================================


class TestDeleteRingingAlarm(unittest.TestCase):
    """TC-C34: handle_delete with a ringing alarm stops it before deletion."""

    def test_tc_c34_delete_ringing_alarm_stops_it(self):
        """TC-C34: Deleting a ringing alarm stops it and removes it."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        alarm.set_ringing()
        alarm_id = str(alarm.alarm_id)

        run_handler(cli.handle_delete, [alarm_id, "y"])

        # Alarm is removed
        self.assertNotIn(alarm.alarm_id, mgr.alarm_ids())
        # Alarm was returned to IDLE before deletion (Phase 3 manager behaviour)
        self.assertEqual(alarm.state, AlarmState.IDLE)


# ===========================================================================
# Additional edge-case tests
# ===========================================================================


class TestCLIEdgeCases(unittest.TestCase):
    """Boundary / edge-case tests for CLIInterface."""

    def test_empty_input_does_not_crash_loop(self):
        """Empty input at prompt is silently ignored."""
        cli, _ = _make_cli()
        # Empty line then exit
        with patch("builtins.input", side_effect=["", "exit"]), \
             patch("sys.stdout", new_callable=StringIO):
            cli.run()
        self.assertTrue(cli._exit_requested)

    def test_handle_list_table_contains_all_headers(self):
        """Table header row includes all five column names."""
        cli, mgr = _make_cli()
        mgr.add_alarm("07:30", label="Test")
        out = run_handler(cli.handle_list, [])
        for header in ["ID", "Time", "Label", "Repeat", "Status"]:
            with self.subTest(header=header):
                self.assertIn(header, out)

    def test_snooze_sets_snooze_until(self):
        """Snooze handler sets snooze_until on the alarm."""
        from datetime import datetime, timedelta
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        alarm.set_ringing()
        before = datetime.now()
        run_handler(cli.handle_snooze, [str(alarm.alarm_id)])
        after = datetime.now()
        self.assertIsNotNone(alarm.snooze_until)
        self.assertGreaterEqual(
            alarm.snooze_until,
            before + timedelta(minutes=SNOOZE_MINUTES),
        )

    def test_stop_clears_snooze_until(self):
        """Stop handler clears snooze_until on the alarm."""
        cli, mgr = _make_cli()
        alarm = mgr.add_alarm("07:30")
        alarm.set_ringing()
        alarm.snooze(5)
        # Manually put back to ringing for stop to work
        alarm.set_ringing()
        run_handler(cli.handle_stop, [str(alarm.alarm_id)])
        self.assertIsNone(alarm.snooze_until)
        self.assertEqual(alarm.state, AlarmState.IDLE)


if __name__ == "__main__":
    unittest.main()

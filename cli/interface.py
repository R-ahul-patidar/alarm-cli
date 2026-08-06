"""
interface.py
============
CLIInterface — interactive command loop and all command handlers.

Responsibilities
----------------
- Present a REPL (Read-Eval-Print Loop) to the user.
- Parse and dispatch the 10 supported commands.
- Collect and validate user input before calling AlarmManager.
- Format and display alarm data as a clean ASCII table.
- Display user-friendly success and error messages.

No business logic lives here — all decisions are delegated to
AlarmManager, validator functions, and Alarm model methods.
"""

from __future__ import annotations

import sys
from typing import Optional

from alarm.alarm import AlarmStatus
from alarm.manager import AlarmManager
from alarm.validator import validate_alarm_id, validate_repeat_days, validate_time
from config.constants import (
    COMMANDS,
    COL_WIDTH_ID,
    COL_WIDTH_LABEL,
    COL_WIDTH_REPEAT,
    COL_WIDTH_STATUS,
    COL_WIDTH_TIME,
    DEFAULT_LABEL,
    HELP_TEXT,
    MSG_ALARM_ADDED,
    MSG_ALARM_DELETED,
    MSG_ALARM_DISABLED,
    MSG_ALARM_ENABLED,
    MSG_ALARM_NOT_RINGING,
    MSG_ALARM_RINGING,
    MSG_ALARM_SNOOZED,
    MSG_ALARM_STOPPED,
    MSG_ALARM_UPDATED,
    MSG_CONFIRM_DELETE,
    MSG_EXIT_INTERRUPT,
    MSG_GOODBYE,
    MSG_NO_ALARMS,
    MSG_UNKNOWN_COMMAND,
    MSG_WELCOME,
    MSG_WELCOME_HINT,
    PROMPT,
    SNOOZE_MINUTES,
    TABLE_HEADERS,
)


class CLIInterface:
    """
    Interactive command-line interface for the Alarm Clock application.

    Parameters
    ----------
    manager : AlarmManager
        The in-memory alarm store (injected dependency).
    scheduler : AlarmScheduler, optional
        Background scheduler; used only to call stop() on exit.
    """

    def __init__(self, manager: AlarmManager, scheduler=None) -> None:
        self._manager = manager
        self._scheduler = scheduler
        self._exit_requested = False

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Start the interactive command loop."""
        print("=" * 50)
        print(f"  {MSG_WELCOME}")
        print(f"  {MSG_WELCOME_HINT}")
        print("=" * 50)

        while not self._exit_requested:
            try:
                raw = input(PROMPT)
            except KeyboardInterrupt:
                print(MSG_EXIT_INTERRUPT)
                self._exit_requested = True
                break
            except EOFError:
                # Handles piped input / non-interactive terminals.
                self._exit_requested = True
                break

            stripped = raw.strip()
            if not stripped:
                continue

            self.dispatch(stripped)

    # ------------------------------------------------------------------
    # Command dispatch
    # ------------------------------------------------------------------

    def dispatch(self, raw: str) -> None:
        """
        Route *raw* input to the appropriate handler.

        Supports both bare commands ('stop') and inline-ID commands
        ('stop 1', 'snooze 2', 'enable 3', etc.) so users can respond
        to alarm alerts in one step.
        """
        parts = raw.split(None, 1)          # split on first whitespace only
        command = parts[0].lower()
        inline_id: Optional[str] = parts[1].strip() if len(parts) > 1 else None

        _id_handlers = {
            "edit":    lambda: self.handle_edit(inline_id),
            "delete":  lambda: self.handle_delete(inline_id),
            "enable":  lambda: self.handle_enable(inline_id),
            "disable": lambda: self.handle_disable(inline_id),
            "snooze":  lambda: self.handle_snooze(inline_id),
            "stop":    lambda: self.handle_stop(inline_id),
        }
        _plain_handlers = {
            "add":  self.handle_add,
            "list": self.handle_list,
            "help": self.handle_help,
            "exit": self.handle_exit,
        }

        if command in _id_handlers:
            _id_handlers[command]()
        elif command in _plain_handlers:
            _plain_handlers[command]()
        else:
            print(MSG_UNKNOWN_COMMAND.format(cmd=raw))

    # ------------------------------------------------------------------
    # Command handlers
    # ------------------------------------------------------------------

    def handle_add(self) -> None:
        """Prompt for alarm details and create a new alarm."""
        time_str = self._prompt_valid_time("Time (HH:MM): ")

        label_input = input(f"Label (Enter for '{DEFAULT_LABEL}'): ").strip()
        label: Optional[str] = label_input if label_input else None

        days_ints = self._prompt_valid_repeat_days(
            "Repeat days (e.g. Mon, Wed, Fri) or Enter for one-time: "
        )

        alarm = self._manager.add_alarm(
            time=time_str,
            label=label,
            repeat_days=days_ints if days_ints else None,
        )
        print(MSG_ALARM_ADDED.format(id=alarm.alarm_id))

    def handle_edit(self, inline_id: Optional[str] = None) -> None:
        """Prompt for an alarm ID and update chosen fields."""
        alarm_id = self._resolve_id("Alarm ID to edit: ", inline_id)
        if alarm_id is None:
            return

        alarm = self._manager.get_alarm(alarm_id)
        d = alarm.to_display_dict()
        print(
            f"  Current → Time: {d['Time']}  Label: {d['Label']}"
            f"  Repeat: {d['Repeat']}  Status: {d['Status']}"
        )

        # Time
        t_input = input(f"New time (Enter to keep '{alarm.time}'): ").strip()
        new_time: Optional[str] = None
        if t_input:
            while True:
                ok, err = validate_time(t_input)
                if ok:
                    new_time = t_input
                    break
                print(err)
                t_input = input(f"New time (Enter to keep '{alarm.time}'): ").strip()
                if not t_input:
                    break

        # Label
        l_input = input(f"New label (Enter to keep '{alarm.label}'): ").strip()
        new_label: Optional[str] = l_input if l_input else None

        # Repeat days
        r_input = input(
            f"New repeat days (Enter to keep '{alarm.repeat_display()}'): "
        ).strip()
        new_days: Optional[list] = None
        if r_input:
            while True:
                parts = [p.strip() for p in r_input.split(",")]
                ok, err, days_ints = validate_repeat_days(parts)
                if ok:
                    new_days = days_ints
                    break
                print(err)
                r_input = input(
                    f"New repeat days (Enter to keep '{alarm.repeat_display()}'): "
                ).strip()
                if not r_input:
                    break

        # Status
        s_input = input(
            f"Status — e=Enable, d=Disable (Enter to keep '{alarm.status_display()}'): "
        ).strip().lower()
        new_status: Optional[AlarmStatus] = None
        if s_input == "e":
            new_status = AlarmStatus.ENABLED
        elif s_input == "d":
            new_status = AlarmStatus.DISABLED

        self._manager.edit_alarm(
            alarm_id,
            time=new_time,
            label=new_label,
            repeat_days=new_days,
            status=new_status,
        )
        print(MSG_ALARM_UPDATED.format(id=alarm_id))

    def handle_delete(self, inline_id: Optional[str] = None) -> None:
        """Prompt for an alarm ID, confirm, and delete it."""
        alarm_id = self._resolve_id("Alarm ID to delete: ", inline_id)
        if alarm_id is None:
            return

        confirm = input(MSG_CONFIRM_DELETE.format(id=alarm_id)).strip().lower()
        if confirm != "y":
            print("Deletion cancelled.")
            return

        self._manager.delete_alarm(alarm_id)
        print(MSG_ALARM_DELETED.format(id=alarm_id))

    def handle_list(self) -> None:
        """Display all alarms in a formatted table."""
        alarms = self._manager.list_alarms()
        if not alarms:
            print(MSG_NO_ALARMS)
            return
        self._print_table(alarms)

    def handle_enable(self, inline_id: Optional[str] = None) -> None:
        """Enable an alarm by ID."""
        alarm_id = self._resolve_id("Alarm ID to enable: ", inline_id)
        if alarm_id is None:
            return
        self._manager.enable_alarm(alarm_id)
        print(MSG_ALARM_ENABLED.format(id=alarm_id))

    def handle_disable(self, inline_id: Optional[str] = None) -> None:
        """Disable an alarm by ID."""
        alarm_id = self._resolve_id("Alarm ID to disable: ", inline_id)
        if alarm_id is None:
            return
        self._manager.disable_alarm(alarm_id)
        print(MSG_ALARM_DISABLED.format(id=alarm_id))

    def handle_snooze(self, inline_id: Optional[str] = None) -> None:
        """Snooze a currently ringing alarm by ID."""
        alarm_id = self._resolve_id("Alarm ID to snooze: ", inline_id)
        if alarm_id is None:
            return
        alarm = self._manager.get_alarm(alarm_id)
        if not alarm.is_ringing():
            print(MSG_ALARM_NOT_RINGING.format(id=alarm_id))
            return
        alarm.snooze(SNOOZE_MINUTES)
        print(MSG_ALARM_SNOOZED.format(id=alarm_id, minutes=SNOOZE_MINUTES))

    def handle_stop(self, inline_id: Optional[str] = None) -> None:
        """Stop a currently ringing alarm by ID."""
        alarm_id = self._resolve_id("Alarm ID to stop: ", inline_id)
        if alarm_id is None:
            return
        alarm = self._manager.get_alarm(alarm_id)
        if not alarm.is_ringing():
            print(MSG_ALARM_NOT_RINGING.format(id=alarm_id))
            return
        alarm.set_idle()
        print(MSG_ALARM_STOPPED.format(id=alarm_id))

    def handle_help(self) -> None:
        """Display the help text."""
        print(HELP_TEXT)

    def handle_exit(self) -> None:
        """Signal the main loop to terminate."""
        self._exit_requested = True
        if self._scheduler is not None:
            self._scheduler.stop()
        print(MSG_GOODBYE)

    # ------------------------------------------------------------------
    # Private prompt helpers
    # ------------------------------------------------------------------

    def _prompt_valid_time(self, prompt_msg: str) -> str:
        """
        Prompt for a time string, re-prompting on invalid input.

        Returns
        -------
        str
            A validated HH:MM time string.
        """
        while True:
            time_str = input(prompt_msg).strip()
            ok, err = validate_time(time_str)
            if ok:
                return time_str
            print(err)

    def _prompt_valid_id(self, prompt_msg: str) -> Optional[int]:
        """
        Prompt once for an alarm ID string and validate it.

        Returns the parsed integer ID on success, or None on failure
        (after printing the error message). Does not loop — a bad ID
        returns the user to the main command prompt.

        Returns
        -------
        int or None
        """
        id_str = input(prompt_msg).strip()
        ok, err = validate_alarm_id(id_str, self._manager.alarm_ids())
        if not ok:
            print(err)
            return None
        return int(id_str)

    def _resolve_id(
        self, prompt_msg: str, inline_id: Optional[str] = None
    ) -> Optional[int]:
        """
        Resolve an alarm ID from an inline argument or by prompting.

        When *inline_id* is provided (e.g. the user typed 'stop 1'),
        it is validated immediately without prompting.  When it is None,
        the user is prompted interactively.

        Returns
        -------
        int or None
        """
        if inline_id is not None:
            ok, err = validate_alarm_id(inline_id, self._manager.alarm_ids())
            if not ok:
                print(err)
                return None
            return int(inline_id)
        return self._prompt_valid_id(prompt_msg)

    def _prompt_valid_repeat_days(self, prompt_msg: str) -> list[int]:
        """
        Prompt for a comma-separated list of repeat days, re-prompting
        on invalid input.

        Returns
        -------
        list[int]
            Sorted list of weekday integers; empty list for one-time alarm.
        """
        while True:
            raw = input(prompt_msg).strip()
            if not raw:
                return []
            parts = [p.strip() for p in raw.split(",")]
            ok, err, days_ints = validate_repeat_days(parts)
            if ok:
                return days_ints
            print(err)

    # ------------------------------------------------------------------
    # Table display
    # ------------------------------------------------------------------

    def _print_table(self, alarms) -> None:
        """
        Print a formatted ASCII table of alarms to stdout.

        Uses the column widths defined in config/constants.py.
        """
        col_widths = {
            "ID":     COL_WIDTH_ID,
            "Time":   COL_WIDTH_TIME,
            "Label":  COL_WIDTH_LABEL,
            "Repeat": COL_WIDTH_REPEAT,
            "Status": COL_WIDTH_STATUS,
        }

        def _row(vals: dict) -> str:
            cells = [
                f" {vals[h]:<{col_widths[h]}} " for h in TABLE_HEADERS
            ]
            return "|" + "|".join(cells) + "|"

        def _separator() -> str:
            segs = ["-" * (col_widths[h] + 2) for h in TABLE_HEADERS]
            return "+" + "+".join(segs) + "+"

        sep = _separator()
        print(sep)
        print(_row({h: h for h in TABLE_HEADERS}))
        print(sep)
        for alarm in alarms:
            d = alarm.to_display_dict()
            # Truncate long values so the table stays aligned.
            row = {
                "ID":     d["ID"][:col_widths["ID"]],
                "Time":   d["Time"][:col_widths["Time"]],
                "Label":  d["Label"][:col_widths["Label"]],
                "Repeat": d["Repeat"][:col_widths["Repeat"]],
                "Status": d["Status"][:col_widths["Status"]],
            }
            print(_row(row))
        print(sep)

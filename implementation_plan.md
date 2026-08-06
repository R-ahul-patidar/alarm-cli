# Implementation Plan
# Alarm Clock CLI Application

**Version:** 1.0
**Date:** 2026-08-06
**Based on:** prd.md v1.0
**Status:** Ready for Execution

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Assumptions](#2-assumptions)
3. [Overall Architecture](#3-overall-architecture)
4. [Recommended Project Structure](#4-recommended-project-structure)
5. [Phase Roadmap Summary](#5-phase-roadmap-summary)
6. [Phase 1 - Project Scaffold and Constants](#phase-1)
7. [Phase 2 - Alarm Model and Validation Layer](#phase-2)
8. [Phase 3 - Alarm Manager CRUD Operations](#phase-3)
9. [Phase 4 - CLI Interface Layer](#phase-4)
10. [Phase 5 - Scheduler and Alarm Trigger Engine](#phase-5)
11. [Phase 6 - Snooze Stop and Active Alarm Management](#phase-6)
12. [Phase 7 - Integration Polish and End-to-End Testing](#phase-7)
13. [Final Integration Checklist](#13-final-integration-checklist)
14. [Final End-to-End Testing Checklist](#14-final-end-to-end-testing-checklist)
15. [Project Completion Checklist](#15-project-completion-checklist)

---

## 1. Project Overview

The Alarm Clock CLI Application is a Python 3.x terminal-only tool that lets users create, manage, and trigger time-based alarms. The full system is divided into seven incremental development phases. Each phase delivers a fully working, testable slice of the application so that the codebase is always in a runnable state and no feature is left half-implemented.

The seven phases cover, in order:

1. Scaffold and constants - establish the project skeleton and all shared configuration.
2. Alarm model and validation - the core data structure and all input-validation rules.
3. Alarm manager - in-memory CRUD operations (add, edit, delete, list, enable, disable).
4. CLI interface - interactive command loop and command dispatch.
5. Scheduler and trigger engine - background thread that fires alarms at the right time.
6. Snooze, stop, and active-alarm management - runtime alarm interaction.
7. Integration, polish, and full end-to-end testing - final verification and cleanup.

---

## 2. Assumptions

| # | Assumption |
|---|-----------|
| A1 | Python 3.8 or later is installed. |
| A2 | The application runs as a foreground process in a standard terminal. |
| A3 | System clock is authoritative; no NTP or external time sync is used. |
| A4 | Alarm precision is minute-level; seconds are ignored for scheduling. |
| A5 | All alarm data is in-memory only and lost on exit. |
| A6 | Only the Python standard library is used (no third-party packages). |
| A7 | Snooze duration is fixed at 5 minutes (not user-configurable in v1.0). |
| A8 | Multiple alarms may share the same time and all must trigger independently. |
| A9 | The scheduler runs in a background thread so the CLI remains responsive. |
| A10 | Time is stored and compared in HH:MM 24-hour format. |

---

## 3. Overall Architecture

`
+-----------------------------+
|         main.py             |   Entry point - wires all layers together
+-----------------------------+
           |
    +------+------+
    |             |
+----------+  +------------------+
| cli/     |  | alarm/           |
| interface|  | scheduler.py     |   Background thread
+----------+  +------------------+
    |              |
    |         +----+----+
    |         |         |
    |    +----------+ +----------+
    |    | manager  | | alarm.py |
    |    +----------+ +----------+
    |         |
    |    +----------+
    |    | validator|
    |    +----------+
    |
+----------+
| config/  |
| constants|
+----------+
`

**Layer responsibilities:**

| Layer | Module | Responsibility |
|-------|--------|----------------|
| Entry | main.py | Bootstrap and start CLI + scheduler |
| CLI | cli/interface.py | Parse commands, collect user input, display output |
| Manager | alarm/manager.py | In-memory CRUD for alarms |
| Model | alarm/alarm.py | Alarm data class, state transitions |
| Scheduler | alarm/scheduler.py | Background thread; triggers alarms at scheduled time |
| Validation | alarm/validator.py | Stateless input-validation functions |
| Constants | config/constants.py | All shared constants and configuration values |

**Key design principles enforced across all phases:**
- No hardcoded magic strings or numbers except in constants.py.
- Business logic lives in manager.py and alarm.py, never in the CLI or scheduler.
- The CLI layer calls validation before calling any manager method.
- The scheduler only reads alarm state; it calls manager methods for mutations.
- Every module is independently importable and testable.
- SOLID: Single responsibility per class/function, dependencies injected where needed.

---

## 4. Recommended Project Structure

`
alarm-cli/
+-- main.py
+-- prd.md
+-- implementation_plan.md
+-- config/
|   +-- __init__.py
|   +-- constants.py
+-- alarm/
|   +-- __init__.py
|   +-- alarm.py
|   +-- manager.py
|   +-- scheduler.py
|   +-- validator.py
+-- cli/
|   +-- __init__.py
|   +-- interface.py
+-- tests/
    +-- __init__.py
    +-- test_alarm.py
    +-- test_manager.py
    +-- test_scheduler.py
    +-- test_validator.py
    +-- test_cli.py
`

---

## 5. Phase Roadmap Summary

| Phase | Title | Deliverable |
|-------|-------|-------------|
| 1 | Project Scaffold and Constants | Runnable skeleton, all constants defined |
| 2 | Alarm Model and Validation Layer | Alarm class + full input validation |
| 3 | Alarm Manager CRUD Operations | In-memory add, edit, delete, list, enable, disable |
| 4 | CLI Interface Layer | Interactive command loop with all 10 commands |
| 5 | Scheduler and Alarm Trigger Engine | Background thread fires alarms at correct time |
| 6 | Snooze, Stop and Active Alarm Management | Snooze and stop interactions fully working |
| 7 | Integration, Polish and End-to-End Testing | All tests pass, application complete |

**Phase dependency chain:**

Phase 1 --> Phase 2 --> Phase 3 --> Phase 4 --> Phase 5 + Phase 6 --> Phase 7

---

---

## Phase 1 - Project Scaffold and Constants {#phase-1}

### Phase Title
Project Scaffold and Constants

### Objective
Establish the complete project skeleton with all directories, placeholder files, and a centralized constants module so that every subsequent phase can build on a stable, consistent foundation.

### Scope
- Create the full directory structure defined in Section 4.
- Implement config/constants.py with every constant used by the application.
- Create all __init__.py files.
- Create stub main.py that prints a welcome message and exits cleanly.
- Verify the project is importable and runnable.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| config/__init__.py | CREATE | Makes config a package |
| config/constants.py | CREATE | All application-wide constants |
| alarm/__init__.py | CREATE | Makes alarm a package |
| alarm/alarm.py | CREATE (stub) | Placeholder for Alarm model |
| alarm/manager.py | CREATE (stub) | Placeholder for AlarmManager |
| alarm/scheduler.py | CREATE (stub) | Placeholder for Scheduler |
| alarm/validator.py | CREATE (stub) | Placeholder for validators |
| cli/__init__.py | CREATE | Makes cli a package |
| cli/interface.py | CREATE (stub) | Placeholder for CLI |
| tests/__init__.py | CREATE | Makes tests a package |
| tests/test_alarm.py | CREATE (stub) | Placeholder test file |
| tests/test_manager.py | CREATE (stub) | Placeholder test file |
| tests/test_scheduler.py | CREATE (stub) | Placeholder test file |
| tests/test_validator.py | CREATE (stub) | Placeholder test file |
| tests/test_cli.py | CREATE (stub) | Placeholder test file |
| main.py | CREATE | Entry point stub |

### Implementation Tasks

- [ ] Create directory structure: config/, alarm/, cli/, tests/
- [ ] Create all __init__.py files (empty)
- [ ] Implement config/constants.py with the following constants:
  - APP_NAME = "Alarm Clock CLI"
  - APP_VERSION = "1.0"
  - TIME_FORMAT = "%H:%M"
  - DEFAULT_LABEL = "Alarm"
  - DEFAULT_STATUS = True  (enabled)
  - SNOOZE_MINUTES = 5
  - VALID_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
  - SHORT_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
  - DAY_MAP - dict mapping short codes and full names to canonical weekday integers (0=Monday)
  - COMMANDS = ["add", "edit", "delete", "list", "enable", "disable", "snooze", "stop", "help", "exit"]
  - PROMPT = "> "
  - TABLE_HEADERS = ["ID", "Time", "Label", "Repeat", "Status"]
  - STATUS_ENABLED = "Enabled"
  - STATUS_DISABLED = "Disabled"
  - MSG_NO_ALARMS = "No alarms configured."
  - MSG_ALARM_NOT_FOUND = "Error: Alarm with ID {id} not found."
  - MSG_INVALID_TIME = "Error: Invalid time format. Use HH:MM (24-hour)."
  - MSG_INVALID_DAY = "Error: '{day}' is not a valid weekday."
  - MSG_ALARM_NOT_RINGING = "Error: Alarm {id} is not currently ringing."
- [ ] Create stub main.py: import constants, print welcome banner, exit cleanly
- [ ] Create stub files for all modules (docstring + pass)

### Deliverables

- Complete directory tree as specified.
- config/constants.py fully implemented with all constants.
- main.py runs without error and prints the welcome banner.
- All packages importable with: python -c "import alarm; import cli; import config"

### Testing Plan

**Constants verification tests (test_validator.py stub):**
- TC-P01: All constants importable from config.constants.
- TC-P02: VALID_DAYS has exactly 7 entries.
- TC-P03: SHORT_DAYS has exactly 7 entries.
- TC-P04: DAY_MAP maps all 14 keys (7 full + 7 short) to integers 0-6.
- TC-P05: SNOOZE_MINUTES == 5.
- TC-P06: TIME_FORMAT == "%H:%M".
- TC-P07: COMMANDS contains all 10 required command strings.

**Functional tests:**
- Run "python main.py" - must exit with code 0 and print welcome banner.
- Run "python -m pytest tests/" - zero failures (all stubs pass trivially).

**Negative tests:**
- Attempt to import a non-existent constant - must raise AttributeError.

### Acceptance Criteria

- [ ] All directories and files exist as specified.
- [ ] config/constants.py exports every constant listed above.
- [ ] python main.py runs without error.
- [ ] All packages are importable.
- [ ] python -m pytest tests/ passes with 0 failures.

---

## Phase 2 - Alarm Model and Validation Layer {#phase-2}

### Phase Title
Alarm Model and Validation Layer

### Objective
Implement the Alarm data model (representing a single alarm) and the complete, reusable input-validation module. These are the two lowest-level building blocks; all higher layers depend on them.

### Scope
- Full Alarm class with all fields, state machine, and helper methods.
- Unique ID generation for each new alarm instance.
- All input-validation functions: time, alarm ID, repeat days.
- Next-occurrence calculation logic for the Alarm model.
- Complete unit tests for the model and validator.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| alarm/alarm.py | IMPLEMENT | Alarm dataclass with all fields and methods |
| alarm/validator.py | IMPLEMENT | All validation functions |
| tests/test_alarm.py | IMPLEMENT | Unit tests for Alarm model |
| tests/test_validator.py | IMPLEMENT | Unit tests for all validators |

### Implementation Tasks

**alarm/alarm.py:**
- [ ] Define AlarmStatus enum: ENABLED, DISABLED
- [ ] Define AlarmState enum: IDLE, RINGING, SNOOZED
- [ ] Implement Alarm class with fields:
  - alarm_id: int (auto-assigned, unique per session)
  - time: str (HH:MM 24-hour format)
  - label: str (defaults to DEFAULT_LABEL)
  - repeat_days: list[int] (weekday integers 0=Mon, 6=Sun; empty = one-time)
  - status: AlarmStatus (defaults to ENABLED)
  - state: AlarmState (defaults to IDLE)
  - snooze_until: datetime | None (None by default)
- [ ] Implement Alarm.__init__
- [ ] Implement Alarm.enable() - sets status to ENABLED
- [ ] Implement Alarm.disable() - sets status to DISABLED
- [ ] Implement Alarm.is_enabled() - True if ENABLED
- [ ] Implement Alarm.is_ringing() - True if state is RINGING
- [ ] Implement Alarm.set_ringing() - transitions to RINGING
- [ ] Implement Alarm.set_idle() - transitions to IDLE, clears snooze_until
- [ ] Implement Alarm.snooze(minutes) - sets SNOOZED, snooze_until = now + minutes
- [ ] Implement Alarm.get_next_occurrence(from_dt) - returns next trigger datetime
- [ ] Implement Alarm.should_trigger(now) - returns True if alarm should fire now
- [ ] Implement Alarm.__repr__ for debugging
- [ ] Implement Alarm.to_display_dict() - display-friendly dict

**alarm/validator.py:**
- [ ] Implement validate_time(time_str) -> tuple[bool, str]:
  - Returns (True, "") on valid; (False, error_message) on invalid
  - Validates: non-empty, HH:MM pattern, hour 00-23, minute 00-59
- [ ] Implement validate_alarm_id(id_str, existing_ids) -> tuple[bool, str]:
  - Validates id_str is a positive integer present in existing_ids
- [ ] Implement validate_repeat_days(days_input) -> tuple[bool, str, list[int]]:
  - Accepts list of day strings (full or short, case-insensitive)
  - Returns (True, "", [ints]) on success; (False, error, []) on failure
  - Empty list is valid (one-time alarm)
- [ ] All validators are pure functions (no side effects)

### Deliverables

- alarm/alarm.py - fully implemented Alarm class with all methods.
- alarm/validator.py - all three validators implemented and documented.
- tests/test_alarm.py - complete unit tests for Alarm model.
- tests/test_validator.py - complete unit tests for all validators.

### Testing Plan

**test_alarm.py - Constructor:**
- TC-A01: Alarm with time only - label defaults, status ENABLED, state IDLE
- TC-A02: Alarm with time and label - stored correctly
- TC-A03: Alarm with repeat_days - stored as integers
- TC-A04: Two alarms in same session - IDs are different
- TC-A05: Alarm ID is a positive integer

**test_alarm.py - Status:**
- TC-A06: enable() sets status to ENABLED
- TC-A07: disable() sets status to DISABLED
- TC-A08: is_enabled() returns True for ENABLED
- TC-A09: is_enabled() returns False for DISABLED

**test_alarm.py - State:**
- TC-A10: set_ringing() transitions state to RINGING
- TC-A11: is_ringing() returns True after set_ringing()
- TC-A12: set_idle() transitions to IDLE and clears snooze_until
- TC-A13: snooze(5) sets SNOOZED and snooze_until ~= now + 5 min

**test_alarm.py - Trigger Logic:**
- TC-A14: should_trigger() True when time matches, ENABLED + IDLE
- TC-A15: should_trigger() False when DISABLED
- TC-A16: should_trigger() False when RINGING
- TC-A17: should_trigger() False when time does not match
- TC-A18: should_trigger() False when today not in repeat_days
- TC-A19: should_trigger() True for one-time alarm when time matches (empty repeat_days)
- TC-A20: should_trigger() False when snooze_until is in future
- TC-A21: should_trigger() True when snooze_until has passed

**test_alarm.py - Next Occurrence:**
- TC-A22: One-time alarm before time - returns today
- TC-A23: One-time alarm after time - returns None
- TC-A24: Repeat alarm - returns next valid day
- TC-A25: Today is valid day and time hasn't passed - returns today
- TC-A26: Today is valid day but time has passed - returns next week

**test_alarm.py - Display:**
- TC-A27: to_display_dict() returns all 5 expected keys
- TC-A28: Repeat days displayed as short-code list (Mon, Wed, Fri)
- TC-A29: One-time alarm displays "Once" for repeat
- TC-A30: Status displayed as "Enabled" / "Disabled" string

**test_validator.py - validate_time:**
- TC-V01: "07:30" - valid
- TC-V02: "00:00" - valid (midnight edge case)
- TC-V03: "23:59" - valid (max time edge case)
- TC-V04: "" - invalid (empty)
- TC-V05: "abc" - invalid (non-numeric)
- TC-V06: "7pm" - invalid (wrong format)
- TC-V07: "25:00" - invalid (hour out of range)
- TC-V08: "12:65" - invalid (minute out of range)
- TC-V09: "1:30" - invalid (missing leading zero)
- TC-V10: "12:3" - invalid (minute not zero-padded)
- TC-V11: "-1:00" - invalid (negative hour)

**test_validator.py - validate_alarm_id:**
- TC-V12: "1" with [1, 2, 3] - valid
- TC-V13: "5" with [1, 2, 3] - invalid (ID not found)
- TC-V14: "abc" with [1] - invalid (not an integer)
- TC-V15: "-1" with [1] - invalid (negative integer)
- TC-V16: "" with [1] - invalid (empty)
- TC-V17: "0" with [1] - invalid (zero not allowed)

**test_validator.py - validate_repeat_days:**
- TC-V18: ["Mon"] - valid, returns [0]
- TC-V19: ["Monday"] - valid, returns [0]
- TC-V20: ["mon"] - valid (case-insensitive)
- TC-V21: ["Mon", "Wed", "Fri"] - valid, returns [0, 2, 4]
- TC-V22: ["Sat", "Sun"] - valid, returns [5, 6]
- TC-V23: [] - valid (one-time alarm)
- TC-V24: ["Funday"] - invalid
- TC-V25: ["123"] - invalid
- TC-V26: ["Mon", "Funday"] - invalid (one bad entry invalidates all)
- TC-V27: ["Mon", "Mon"] - duplicates removed

### Acceptance Criteria

- [ ] Alarm class instantiates with correct defaults.
- [ ] All 30 Alarm unit tests pass.
- [ ] All 27 validator unit tests pass.
- [ ] No hardcoded strings in alarm.py or validator.py (all from constants).
- [ ] All functions have docstrings.
- [ ] python -m pytest tests/test_alarm.py tests/test_validator.py - 0 failures.

---

## Phase 3 - Alarm Manager CRUD Operations {#phase-3}

### Phase Title
Alarm Manager CRUD Operations

### Objective
Implement the AlarmManager class which manages the in-memory collection of alarms and exposes the full set of CRUD operations: add, edit, delete, list, enable, and disable. The manager is the single source of truth for alarm state throughout the session.

### Scope
- AlarmManager class with in-memory storage.
- Add, edit, delete, list, enable, disable operations.
- ID management and lookup.
- Integration with the Alarm model and validator.
- Complete unit tests.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| alarm/manager.py | IMPLEMENT | AlarmManager class with all CRUD methods |
| tests/test_manager.py | IMPLEMENT | Unit tests for AlarmManager |

### Implementation Tasks

**alarm/manager.py:**
- [ ] Implement AlarmManager class with internal storage: _alarms: dict[int, Alarm]
- [ ] No class-level singletons; manager is instantiated once in main.py
- [ ] Implement add_alarm(time, label=None, repeat_days=None, status=None) -> Alarm
  - Validates time (raises ValueError on invalid)
  - Creates Alarm instance, stores in _alarms, returns it
- [ ] Implement edit_alarm(alarm_id, time=None, label=None, repeat_days=None, status=None) -> Alarm
  - Looks up by ID (raises KeyError if not found)
  - Updates only provided fields (None = no change)
  - Validates new time if provided
  - Returns updated alarm
- [ ] Implement delete_alarm(alarm_id) -> Alarm
  - Looks up alarm (raises KeyError if not found)
  - Removes from _alarms
  - Returns the deleted alarm so caller can stop it if ringing
- [ ] Implement get_alarm(alarm_id) -> Alarm
  - Returns alarm by ID (raises KeyError if not found)
- [ ] Implement list_alarms() -> list[Alarm]
  - Returns list sorted by ID; empty list if no alarms
- [ ] Implement enable_alarm(alarm_id) -> Alarm
  - Gets alarm, calls alarm.enable(), returns alarm
- [ ] Implement disable_alarm(alarm_id) -> Alarm
  - Gets alarm, calls alarm.disable(), returns alarm
- [ ] Implement get_all_enabled() -> list[Alarm]
  - Returns all alarms where is_enabled() is True; used by scheduler
- [ ] Implement get_ringing_alarms() -> list[Alarm]
  - Returns all alarms where is_ringing() is True
- [ ] Implement alarm_ids() -> list[int]
  - Returns all current alarm IDs (for validation use)

### Deliverables

- alarm/manager.py - complete AlarmManager implementation.
- tests/test_manager.py - complete unit tests.

### Testing Plan

**add_alarm:**
- TC-M01: Add alarm with only time - stored, returned with correct defaults
- TC-M02: Add alarm with all fields - all fields stored correctly
- TC-M03: Add two alarms - IDs are unique
- TC-M04: Add alarm with invalid time - raises ValueError
- TC-M05: add_alarm returns the new Alarm object

**edit_alarm:**
- TC-M06: Edit time - time updated, other fields unchanged
- TC-M07: Edit label - label updated, other fields unchanged
- TC-M08: Edit repeat_days - repeat_days updated
- TC-M09: Edit status - status updated
- TC-M10: Edit with all None args - alarm unchanged
- TC-M11: Edit with invalid time - raises ValueError
- TC-M12: Edit non-existent ID - raises KeyError

**delete_alarm:**
- TC-M13: Delete existing alarm - removed, returned alarm object
- TC-M14: Delete and confirm get_alarm raises KeyError afterwards
- TC-M15: Delete non-existent ID - raises KeyError

**get_alarm:**
- TC-M16: Get existing alarm - returns correct alarm
- TC-M17: Get non-existent alarm - raises KeyError

**list_alarms:**
- TC-M18: Empty manager - returns empty list
- TC-M19: One alarm - returns list with one item
- TC-M20: Multiple alarms - sorted by ID

**enable_alarm / disable_alarm:**
- TC-M21: Enable a disabled alarm - status becomes ENABLED
- TC-M22: Disable an enabled alarm - status becomes DISABLED
- TC-M23: Enable non-existent alarm - raises KeyError
- TC-M24: Disable non-existent alarm - raises KeyError

**get_all_enabled:**
- TC-M25: Mix of enabled/disabled - only enabled returned
- TC-M26: All disabled - returns empty list
- TC-M27: All enabled - all returned

**get_ringing_alarms:**
- TC-M28: No ringing alarms - returns empty list
- TC-M29: One ringing alarm - returned correctly

**alarm_ids:**
- TC-M30: Returns correct list of IDs
- TC-M31: Empty manager - returns empty list

### Acceptance Criteria

- [ ] All 31 manager unit tests pass.
- [ ] AlarmManager maintains correct in-memory state across all operations.
- [ ] delete_alarm removes the alarm completely.
- [ ] Manager never duplicates IDs.
- [ ] No business logic in manager beyond CRUD; validation done by validator.
- [ ] python -m pytest tests/test_manager.py - 0 failures.

---

## Phase 4 - CLI Interface Layer {#phase-4}

### Phase Title
CLI Interface Layer

### Objective
Implement the interactive command-line interface including the main event loop, all 10 commands (add, edit, delete, list, enable, disable, snooze, stop, help, exit), user-input collection, validation feedback, and formatted tabular output. At the end of this phase the application is fully interactive for all CRUD operations.

### Scope
- Interactive REPL in cli/interface.py.
- All 10 command handlers.
- Tabular display of alarms.
- User-friendly input prompts and error messages.
- Integration with AlarmManager and validator.
- Update main.py to launch the CLI.
- Unit tests for command handlers using mocking.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| cli/interface.py | IMPLEMENT | Full CLI loop and all command handlers |
| main.py | MODIFY | Launch CLI with AlarmManager instance |
| tests/test_cli.py | IMPLEMENT | Unit tests for CLI command handlers |

### Implementation Tasks

**cli/interface.py:**
- [ ] Implement CLIInterface class accepting AlarmManager instance (DI)
- [ ] Implement run() - main loop:
  - Print welcome banner
  - Loop: print prompt, read input, strip/lowercase, dispatch to handler
  - Handle KeyboardInterrupt gracefully
  - Exit loop on 'exit' command
- [ ] Implement dispatch(command) - routes command string to handler
  - Unknown command: print "Unknown command. Type 'help' for a list of commands."
- [ ] Implement handle_add():
  - Prompt for time (validate; re-prompt on error)
  - Prompt for label (optional; Enter = default)
  - Prompt for repeat days (optional; comma-separated or Enter for one-time)
  - Validate repeat days
  - Call manager.add_alarm()
  - Print "Alarm {id} added successfully."
- [ ] Implement handle_edit():
  - Prompt for alarm ID; validate
  - Show current alarm details
  - Prompt for each field (Enter = keep current)
  - Call manager.edit_alarm() with only changed fields
  - Print "Alarm {id} updated successfully."
- [ ] Implement handle_delete():
  - Prompt for alarm ID; validate
  - Prompt for confirmation ("Are you sure? [y/N]")
  - If alarm is ringing, call alarm.set_idle() before deletion
  - Call manager.delete_alarm()
  - Print "Alarm {id} deleted."
- [ ] Implement handle_list():
  - Call manager.list_alarms()
  - If empty: print MSG_NO_ALARMS
  - Else: print formatted ASCII table with all columns
- [ ] Implement _print_table(alarms) - clean ASCII table with aligned columns
- [ ] Implement handle_enable():
  - Prompt for alarm ID; validate
  - Call manager.enable_alarm()
  - Print "Alarm {id} enabled."
- [ ] Implement handle_disable():
  - Prompt for alarm ID; validate
  - Call manager.disable_alarm()
  - Print "Alarm {id} disabled."
- [ ] Implement handle_snooze():
  - Prompt for alarm ID; validate
  - Check alarm is ringing; if not, print error and return
  - Call alarm.snooze(SNOOZE_MINUTES)
  - Print "Alarm {id} snoozed for {SNOOZE_MINUTES} minutes."
- [ ] Implement handle_stop():
  - Prompt for alarm ID; validate
  - Check alarm is ringing; if not, print error and return
  - Call alarm.set_idle()
  - Print "Alarm {id} stopped."
- [ ] Implement handle_help() - print all 10 commands with descriptions
- [ ] Implement handle_exit() - print "Goodbye!" and return exit signal

**main.py:**
- [ ] Import AlarmManager, CLIInterface, AlarmScheduler
- [ ] Instantiate AlarmManager
- [ ] Instantiate CLIInterface(manager)
- [ ] Call cli.run()

### Deliverables

- cli/interface.py - all 10 commands implemented and wired.
- main.py - launches CLI correctly.
- tests/test_cli.py - unit tests using unittest.mock.
- Application is fully interactive for all CRUD operations.

### Testing Plan

Use unittest.mock to mock AlarmManager and input() for all tests.

**handle_add:**
- TC-C01: Valid time and label - manager.add_alarm called with correct args
- TC-C02: Invalid time on first attempt, valid on second - prompts again
- TC-C03: Empty label - default label used
- TC-C04: Valid repeat days - parsed and passed to manager
- TC-C05: Invalid repeat days - error shown, re-prompted
- TC-C06: No repeat days (Enter) - one-time alarm created

**handle_edit:**
- TC-C07: Valid ID, all fields changed - manager.edit_alarm called
- TC-C08: Invalid ID - error shown
- TC-C09: All fields kept (Enter) - edit called with None for unchanged fields

**handle_delete:**
- TC-C10: Valid ID, confirmed with 'y' - manager.delete_alarm called
- TC-C11: Valid ID, declined with 'n' - manager.delete_alarm NOT called
- TC-C12: Invalid ID - error shown

**handle_list:**
- TC-C13: Empty manager - "No alarms configured." printed
- TC-C14: Two alarms - table printed with correct data

**handle_enable / handle_disable:**
- TC-C15: Valid ID - manager.enable_alarm called, success message printed
- TC-C16: Invalid ID for enable - error shown
- TC-C17: Valid ID - manager.disable_alarm called, success message printed
- TC-C18: Invalid ID for disable - error shown

**handle_snooze:**
- TC-C19: Ringing alarm - alarm.snooze called, success message printed
- TC-C20: Non-ringing alarm - error message printed
- TC-C21: Invalid ID - error shown

**handle_stop:**
- TC-C22: Ringing alarm - alarm.set_idle called, success message printed
- TC-C23: Non-ringing alarm - error message printed
- TC-C24: Invalid ID - error shown

**handle_help:**
- TC-C25: All 10 commands listed in output

**dispatch:**
- TC-C26: Unknown command - "Unknown command" message printed
- TC-C27: All 10 valid commands route to correct handler

**handle_exit:**
- TC-C28: Main loop terminates after 'exit'

**KeyboardInterrupt:**
- TC-C29: Ctrl+C prints exit message and terminates cleanly

### Acceptance Criteria

- [ ] All 29 CLI unit tests pass.
- [ ] python main.py launches an interactive session.
- [ ] All CRUD commands work end-to-end.
- [ ] Invalid inputs re-prompt the user rather than crashing.
- [ ] help lists all 10 commands.
- [ ] exit terminates cleanly.
- [ ] python -m pytest tests/test_cli.py - 0 failures.

---

## Phase 5 - Scheduler and Alarm Trigger Engine {#phase-5}

### Phase Title
Scheduler and Alarm Trigger Engine

### Objective
Implement the background scheduling engine that continuously monitors the system clock and triggers all eligible alarms at the correct time. The scheduler runs in a separate daemon thread so the CLI remains responsive. This phase makes alarms actually ring.

### Scope
- AlarmScheduler class running in a background daemon thread.
- Time-matching logic at minute granularity.
- Triggering mechanism (terminal bell + printed alert).
- Thread safety for shared alarm state.
- One-time alarm expiry after trigger.
- Multiple-alarm simultaneous trigger.
- Integration with AlarmManager.
- Unit tests for all scheduling logic.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| alarm/scheduler.py | IMPLEMENT | Background alarm scheduler |
| main.py | MODIFY | Start scheduler thread before CLI |
| tests/test_scheduler.py | IMPLEMENT | Unit tests for scheduler |

### Implementation Tasks

**alarm/scheduler.py:**
- [ ] Implement AlarmScheduler class:
  - Constructor accepts AlarmManager instance
  - Internal threading.Thread (daemon=True)
  - _running: bool flag
  - _triggered_this_minute: set of alarm IDs triggered in current minute
- [ ] Implement start() - starts the background thread
- [ ] Implement stop() - sets _running = False, joins thread
- [ ] Implement _run() - main loop:
  - Sleep 1 second per iteration
  - On each tick, get current datetime
  - If new minute detected (current minute != last minute):
    - Clear _triggered_this_minute
    - Update last minute
  - For each enabled alarm not yet triggered this minute:
    - Call alarm.should_trigger(now)
    - If True: call _trigger_alarm(alarm)
- [ ] Implement _trigger_alarm(alarm):
  - Add alarm ID to _triggered_this_minute
  - Call alarm.set_ringing()
  - Print prominent alert to terminal
  - Print terminal bell character for audio alert
  - If one-time alarm (empty repeat_days): call alarm.disable() after trigger
- [ ] Thread safety:
  - Use threading.Lock around reads/writes to shared alarm state
  - Lock acquired in _trigger_alarm and when reading alarm state
- [ ] Implement _get_current_minute(dt) -> str
  - Returns "HH:MM" string for the given datetime

**main.py:**
- [ ] Instantiate AlarmScheduler(manager)
- [ ] Call scheduler.start() before cli.run()
- [ ] On exit: call scheduler.stop()
- [ ] Wrap in try/finally to ensure scheduler is always stopped

### Deliverables

- alarm/scheduler.py - fully implemented and thread-safe.
- main.py - starts and stops scheduler correctly.
- tests/test_scheduler.py - unit tests using mocking and threading.
- Alarms actually ring in the terminal at the correct time.

### Testing Plan

Use unittest.mock to mock datetime.now(), AlarmManager, and Alarm.should_trigger.

**_get_current_minute:**
- TC-S01: datetime(2026, 8, 6, 7, 30, 0) returns "07:30"
- TC-S02: datetime(2026, 8, 6, 0, 0, 0) returns "00:00"
- TC-S03: datetime(2026, 8, 6, 23, 59, 59) returns "23:59"

**_trigger_alarm:**
- TC-S04: Alarm transitions to RINGING state
- TC-S05: Alarm ID added to _triggered_this_minute
- TC-S06: One-time alarm (empty repeat_days) disabled after trigger
- TC-S07: Repeat alarm remains enabled after trigger

**Trigger loop:**
- TC-S08: Enabled alarm with matching time and day - triggered
- TC-S09: Disabled alarm - NOT triggered
- TC-S10: Alarm already triggered this minute - NOT triggered again

**Multiple alarms at same time:**
- TC-S11: Two enabled alarms at same time - both triggered
- TC-S12: One enabled + one disabled at same time - only enabled triggers

**Minute boundary:**
- TC-S13: New minute detected - _triggered_this_minute cleared
- TC-S14: Same minute - already-triggered alarms not re-triggered

**Thread:**
- TC-S15: start() launches daemon thread
- TC-S16: stop() sets _running = False and thread exits

**Scheduling logic:**
- TC-S17: Alarm for today at a past time - next trigger is next valid day
- TC-S18: Alarm for today at a future time - triggers today
- TC-S19: Alarm with repeat days excluding today - not triggered today

### Acceptance Criteria

- [ ] All 19 scheduler unit tests pass.
- [ ] Background thread starts as a daemon thread.
- [ ] Alarms ring at the correct minute in live testing.
- [ ] Multiple alarms at the same time all trigger.
- [ ] Disabled alarms never trigger.
- [ ] One-time alarms do not repeat.
- [ ] CLI remains responsive while scheduler runs.
- [ ] python -m pytest tests/test_scheduler.py - 0 failures.

---

## Phase 6 - Snooze Stop and Active Alarm Management {#phase-6}

### Phase Title
Snooze, Stop and Active Alarm Management

### Objective
Fully implement and wire the snooze and stop features so that users can interact with ringing alarms. Ensure that snoozing correctly defers only the current occurrence and that stopping returns the alarm to idle state without deleting it. Handle the edge case of deleting a currently ringing alarm.

### Scope
- Snooze: defers current ring by SNOOZE_MINUTES, does not affect repeat schedule.
- Stop: returns alarm to IDLE state immediately.
- Delete-while-ringing: alarm is stopped then deleted.
- Scheduler re-evaluates snoozed alarms using snooze_until.
- Update CLI handle_snooze and handle_stop to be fully operational.
- Update CLI handle_delete to call stop if alarm is ringing.
- Additional unit tests for snooze/stop interactions.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| alarm/alarm.py | VERIFY / EXTEND | Confirm snooze/stop methods and snooze_until logic |
| alarm/scheduler.py | MODIFY | Evaluate snooze_until when checking should_trigger |
| cli/interface.py | MODIFY | handle_snooze and handle_stop fully wired |
| tests/test_alarm.py | EXTEND | Additional snooze/stop edge case tests |
| tests/test_manager.py | EXTEND | Delete ringing alarm test |
| tests/test_cli.py | EXTEND | Full snooze/stop CLI tests |
| tests/test_scheduler.py | EXTEND | Snooze re-evaluation tests |

### Implementation Tasks

**Snooze Logic (alarm/alarm.py - verify/extend):**
- [ ] Confirm snooze(minutes) sets:
  - state = AlarmState.SNOOZED
  - snooze_until = datetime.now() + timedelta(minutes=minutes)
- [ ] Confirm should_trigger() checks snooze_until:
  - Returns False if snooze_until is not None and now < snooze_until
  - Returns True if snooze_until has passed
  - When snooze expires and alarm re-triggers: set_ringing() called, snooze_until reset to None

**Snooze past midnight edge case:**
- [ ] Verify snooze_until datetime is calculated correctly when snooze crosses midnight
  - E.g., alarm at 23:57, snoozed -> snooze_until = 00:02 next day
  - should_trigger() must compare full datetimes (not just time strings)

**Stop Logic (alarm/alarm.py - verify):**
- [ ] Confirm set_idle() sets state = IDLE, snooze_until = None
- [ ] Confirm that after set_idle(), alarm can ring again at next scheduled occurrence

**Delete while ringing (alarm/manager.py - extend):**
- [ ] Modify delete_alarm() to:
  - Before removing from _alarms, if alarm.is_ringing(): call alarm.set_idle()
  - Then remove from _alarms
  - Ensures scheduler does not reference a deleted ringing alarm

**Scheduler (alarm/scheduler.py - extend):**
- [ ] In _run(), handle re-ring for snoozed alarms:
  - In each tick, check alarms in SNOOZED state where snooze_until <= now
  - Re-trigger those alarms (call _trigger_alarm)

**CLI (cli/interface.py - verify):**
- [ ] Verify handle_snooze():
  - Gets alarm by ID
  - Checks alarm.is_ringing() - if not, prints error
  - Calls alarm.snooze(SNOOZE_MINUTES)
  - Prints snooze confirmation message
- [ ] Verify handle_stop():
  - Gets alarm by ID
  - Checks alarm.is_ringing() - if not, prints error
  - Calls alarm.set_idle()
  - Prints stop confirmation message
- [ ] Update handle_delete():
  - After confirming deletion, check alarm.is_ringing()
  - If ringing: call alarm.set_idle() before deletion

### Deliverables

- Snooze fully functional: defers current ring, re-rings after snooze expires.
- Stop fully functional: returns alarm to idle immediately.
- Delete-while-ringing handled: alarm stops before deletion.
- All snooze/stop edge case tests pass.

### Testing Plan

**Extended test_alarm.py:**
- TC-A31: Snooze sets SNOOZED and snooze_until ~= now + 5 min
- TC-A32: After snooze, should_trigger() False while snooze_until in future
- TC-A33: After snooze_until passes, should_trigger() True again
- TC-A34: set_idle() clears snooze_until and sets state to IDLE
- TC-A35: Snooze past midnight - snooze_until date is next day

**Extended test_manager.py:**
- TC-M32: Delete ringing alarm - alarm.set_idle called before deletion
- TC-M33: Delete ringing alarm - alarm no longer retrievable after deletion

**Extended test_cli.py:**
- TC-C30: handle_snooze() - ringing alarm snoozed, success message shown
- TC-C31: handle_snooze() - non-ringing alarm, error message shown
- TC-C32: handle_stop() - ringing alarm stopped, success message shown
- TC-C33: handle_stop() - non-ringing alarm, error message shown
- TC-C34: handle_delete() - ringing alarm stopped then deleted

**Extended test_scheduler.py:**
- TC-S20: Snoozed alarm not triggered while snooze_until in future
- TC-S21: Snoozed alarm re-triggered when snooze_until passes
- TC-S22: Snoozed alarm re-triggered, snooze_until cleared

### Acceptance Criteria

- [ ] Snooze defers the current ring by exactly 5 minutes.
- [ ] Snooze does not affect future repeat-day occurrences.
- [ ] Stop immediately returns alarm to IDLE.
- [ ] Deleting a ringing alarm stops it first.
- [ ] Snooze past midnight wraps correctly.
- [ ] All extended tests (TC-A31-35, TC-M32-33, TC-C30-34, TC-S20-22) pass.
- [ ] python -m pytest tests/ - 0 failures across all test files.

---

## Phase 7 - Integration, Polish and End-to-End Testing {#phase-7}

### Phase Title
Integration, Polish and End-to-End Testing

### Objective
Perform full integration of all phases, polish the user experience, verify every requirement in the PRD is met, run the complete test suite, and produce the final deliverable application.

### Scope
- Full application wired from main.py through all layers.
- Consistent, user-friendly error messages using constants.
- Clean formatted terminal output.
- Complete test suite with 100% coverage of all PRD-specified test cases.
- Code review for PEP 8 compliance, no hardcoded values, proper docstrings.
- Final README.md with usage instructions.

### Files and Modules

| File | Action | Purpose |
|------|--------|---------|
| main.py | FINALIZE | Fully wired entry point |
| cli/interface.py | POLISH | Final UX polish, consistent messages |
| alarm/alarm.py | REVIEW | PEP 8, docstrings |
| alarm/manager.py | REVIEW | PEP 8, docstrings |
| alarm/scheduler.py | REVIEW | PEP 8, docstrings |
| alarm/validator.py | REVIEW | PEP 8, docstrings |
| config/constants.py | REVIEW | Ensure all strings/values centralized |
| tests/ | FINALIZE | Ensure all PRD Section 10 test cases covered |
| README.md | CREATE | Usage instructions |

### Implementation Tasks

**Integration:**
- [ ] Wire main.py:
  - Create AlarmManager
  - Create AlarmScheduler(manager)
  - Create CLIInterface(manager, scheduler)
  - scheduler.start() before cli.run()
  - scheduler.stop() in finally block on exit
- [ ] Ensure handle_exit() signals scheduler to stop before exiting

**Polish:**
- [ ] Replace any remaining hardcoded strings with constants
- [ ] Standardize all user-facing messages using constants
- [ ] Add input prompt formatting (show current value in edit prompts)
- [ ] Ensure list command table is properly aligned regardless of content length
- [ ] Print clear separator line before and after alarm trigger alerts
- [ ] Ensure all error messages are on separate lines from prompts
- [ ] Add graceful shutdown message on exit

**Code Quality:**
- [ ] Run python -m py_compile on all files - zero syntax errors
- [ ] Check all modules have module-level docstrings
- [ ] Check all public methods have docstrings
- [ ] Verify no print() in business logic layers (alarm.py, manager.py)
- [ ] Verify no hardcoded strings outside constants.py
- [ ] Verify all imports are clean (no unused imports)

**README.md:**
- [ ] Project title and description
- [ ] Requirements: Python 3.8+
- [ ] How to run: python main.py
- [ ] How to run tests: python -m pytest tests/
- [ ] Command reference table (all 10 commands)
- [ ] Example session walkthrough

### Deliverables

- Fully functional, production-quality Alarm Clock CLI application.
- Complete test suite with all PRD-specified test cases.
- README.md with usage instructions.
- Zero test failures across the full suite.

### Testing Plan

**Full PRD Test Coverage Verification:**

| PRD Test Case | Test IDs | Must Pass |
|---------------|----------|-----------|
| Add alarm | TC-M01 to TC-M05 | Yes |
| Edit alarm | TC-M06 to TC-M12 | Yes |
| Delete alarm | TC-M13 to TC-M15 | Yes |
| Delete ringing alarm | TC-M32, TC-M33 | Yes |
| List alarms | TC-M18 to TC-M20 | Yes |
| Enable alarm | TC-M21, TC-M23 | Yes |
| Disable alarm | TC-M22, TC-M24 | Yes |
| Snooze alarm | TC-A31 to TC-A33, TC-C30-C31 | Yes |
| Stop alarm | TC-A34, TC-C32-C33 | Yes |
| Alarm trigger logic | TC-S08 | Yes |
| Next occurrence calculation | TC-A22 to TC-A26, TC-S17-S19 | Yes |
| Multiple alarms at same time | TC-S11, TC-S12 | Yes |
| Disabled alarm does not trigger | TC-S09, TC-A15 | Yes |
| One-time alarm does not repeat | TC-S06, TC-A19 | Yes |
| Time validation valid | TC-V01 to TC-V03 | Yes |
| Time validation invalid | TC-V04 to TC-V11 | Yes |
| Alarm ID valid | TC-V12 | Yes |
| Alarm ID invalid | TC-V13 to TC-V17 | Yes |
| Repeat day valid | TC-V18 to TC-V23 | Yes |
| Repeat day invalid | TC-V24 to TC-V27 | Yes |
| Add alarm at midnight | TC-V02 | Yes |
| Snooze past midnight | TC-A35 | Yes |
| Edit non-existent alarm | TC-M12 | Yes |
| Delete non-existent alarm | TC-M15 | Yes |
| Stop not ringing | TC-C33 | Yes |
| Snooze not ringing | TC-C31 | Yes |
| No alarms in list | TC-M18, TC-C13 | Yes |

**End-to-End Manual Test Scenarios:**

Scenario 1 - Basic alarm lifecycle:
1. Launch python main.py
2. Add alarm for 1 minute from now, label "Test", no repeat
3. Run list - alarm appears with correct fields
4. Wait 1 minute - alarm rings
5. Type stop {id} - alarm stops
6. Run list - alarm still exists, status Enabled
7. Type exit - application exits cleanly

Scenario 2 - Snooze and re-ring:
1. Add alarm for current minute
2. Alarm rings
3. Type snooze {id}
4. Alarm stops ringing, snooze_until = now + 5 min
5. Wait 5 minutes - alarm rings again
6. Type stop {id}

Scenario 3 - Disable alarm:
1. Add alarm for 1 minute from now
2. Type disable {id}
3. Wait 1 minute - alarm does NOT ring
4. Type enable {id}
5. Add new alarm for 1 minute - alarm rings

Scenario 4 - Multiple alarms same time:
1. Add three alarms for same time, all enabled
2. Wait - all three ring simultaneously
3. Stop each individually

Scenario 5 - Edit alarm:
1. Add alarm for 5 minutes from now
2. edit {id} - change time to 1 minute from now
3. Wait 1 minute - alarm rings at new time

Scenario 6 - Delete ringing alarm:
1. Add alarm for current minute
2. Alarm rings
3. Type delete {id} and confirm
4. Alarm stops ringing and is removed from list

Scenario 7 - Input validation:
1. Type add, enter "25:00" for time - error shown, re-prompted
2. Enter "abc" - error shown, re-prompted
3. Enter "07:30" - accepted
4. Enter "Funday" for repeat - error shown, re-prompted
5. Enter "Mon, Wed" - accepted

Scenario 8 - Help and unknown command:
1. Type help - all 10 commands listed
2. Type foo - "Unknown command" message shown

### Acceptance Criteria

- [ ] All unit tests pass: python -m pytest tests/ -v shows 0 failures
- [ ] Total test count meets or exceeds all PRD test cases (90+ tests)
- [ ] Application starts and responds to all 10 commands
- [ ] All 8 end-to-end scenarios work as described
- [ ] No hardcoded strings or values outside constants.py
- [ ] No syntax errors in any module
- [ ] All public methods have docstrings
- [ ] PEP 8 compliance verified
- [ ] README.md exists and is accurate
- [ ] Application exits cleanly with no hanging threads

---

## 13. Final Integration Checklist

- [ ] python main.py launches without error
- [ ] Welcome banner displays APP_NAME and APP_VERSION
- [ ] All 10 commands respond correctly
- [ ] add - creates alarm with correct fields and unique ID
- [ ] edit - updates only the specified fields
- [ ] delete - removes alarm; stops it if ringing
- [ ] list - displays tabular output; "No alarms configured." if empty
- [ ] enable / disable - toggles status correctly
- [ ] snooze - works only on ringing alarms; defers 5 min
- [ ] stop - works only on ringing alarms; returns to IDLE
- [ ] help - lists all commands
- [ ] exit - shuts down scheduler thread and exits cleanly
- [ ] Background scheduler fires alarms at the correct minute
- [ ] Multiple alarms at the same time all trigger
- [ ] Disabled alarms never trigger
- [ ] One-time alarms do not repeat
- [ ] All input validation rejects invalid values and re-prompts
- [ ] All error messages are user-friendly and consistent
- [ ] No modules import from cli/ or main.py (no circular dependencies)
- [ ] config/constants.py is the only place strings/numbers are defined

---

## 14. Final End-to-End Testing Checklist

- [ ] Scenario 1 - Basic alarm lifecycle - PASS
- [ ] Scenario 2 - Snooze and re-ring - PASS
- [ ] Scenario 3 - Disable alarm - PASS
- [ ] Scenario 4 - Multiple alarms same time - PASS
- [ ] Scenario 5 - Edit alarm - PASS
- [ ] Scenario 6 - Delete ringing alarm - PASS
- [ ] Scenario 7 - Input validation - PASS
- [ ] Scenario 8 - Help and unknown command - PASS
- [ ] python -m pytest tests/ -v - 0 failures - PASS
- [ ] python -m py_compile main.py alarm/*.py cli/*.py config/*.py - PASS

---

## 15. Project Completion Checklist

- [ ] All 7 phases completed and signed off
- [ ] All acceptance criteria for every phase met
- [ ] Full test suite passing
- [ ] All 8 end-to-end scenarios passing
- [ ] Code reviewed for PEP 8 compliance
- [ ] No hardcoded values anywhere except constants.py
- [ ] All public methods documented with docstrings
- [ ] README.md complete and accurate
- [ ] Project structure matches the specification in Section 4
- [ ] Final commit message: "feat: Alarm Clock CLI v1.0 - complete implementation"

---

*End of Implementation Plan - Alarm Clock CLI Application v1.0*

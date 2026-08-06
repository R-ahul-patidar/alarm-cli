# Alarm Clock CLI Application

A modular, zero-dependency, Python-based Command Line Interface (CLI) Alarm Clock application built with clean architecture, background scheduling, in-memory state management, and 100% test coverage.

---

## 📘 Project Overview

**Alarm Clock CLI** provides full alarm lifecycle management directly within the terminal. It features minute-level alarm scheduling, customizable repeat days, interactive status management (enable/disable), snooze functionality, real-time background evaluation, formatted ASCII table output, and flexible inline command syntax (e.g., `stop 1` or `snooze 1`).

### Core Highlights

- **Pure In-Memory Storage**: Alarms exist in memory during application runtime with zero external database or file system persistence requirements.
- **Background Daemon Scheduler**: Time monitoring runs on a dedicated thread, checking alarms every second while allowing full CLI interaction.
- **24-Hour Time Format**: Minute-precision scheduling using standard `HH:MM` format (00:00 to 23:59).
- **Flexible Repeat Days**: Set one-time alarms or specify custom repeat days (e.g., `Mon, Wed, Fri` or `Monday, Tuesday`).
- **Inline Command Syntax**: Support for both interactive prompts and direct inline command arguments (e.g., `stop 1`, `snooze 1`, `enable 2`, `delete 3`).
- **Clean Architecture & SOLID Principles**: Decoupled domain models, stateless validators, central config/constants, in-memory storage manager, thread-safe background scheduler, and CLI presentation layer.
- **High Quality Test Suite**: 197 unit tests covering all components and edge cases.

---

## 🏗️ Architecture & Module Organization

```text
alarm-cli/
├── config/
│   ├── __init__.py
│   └── constants.py       # Centralized configuration, error messages, and prompt strings
├── alarm/
│   ├── __init__.py
│   ├── alarm.py           # Domain Model: Alarm, AlarmStatus, AlarmState & state machine logic
│   ├── validator.py       # Stateless Validation: Time format, ID validation, repeat day parsing
│   ├── manager.py         # Data Layer: In-memory CRUD operations & alarm collections
│   └── scheduler.py       # Engine: Background daemon thread for real-time alarm trigger evaluation
├── cli/
│   ├── __init__.py
│   └── interface.py       # Presentation Layer: REPL command loop, table formatter & handlers
├── tests/
│   ├── __init__.py
│   ├── test_alarm.py      # Unit tests for Alarm domain model & scheduling logic (TC-A01 to TC-A35)
│   ├── test_validator.py  # Unit tests for constants & validator functions (TC-P01 to TC-P07, TC-V01 to TC-V27)
│   ├── test_manager.py    # Unit tests for AlarmManager operations (TC-M01 to TC-M33)
│   ├── test_cli.py        # Unit tests for CLI presentation & dispatching (TC-C01 to TC-C34)
│   └── test_scheduler.py  # Unit tests for AlarmScheduler thread & tick loop (TC-S01 to TC-S22)
└── main.py                # Application entry point & thread lifecycle bootstrap
```

---

## 💻 Technical Requirements

- **Python Version**: Python 3.9+
- **External Dependencies**: Standard Python Library only (optional `pytest` for test execution).
- **Time Format**: 24-Hour (`HH:MM`)
- **Execution Mode**: CLI / Terminal Interactive REPL

---

## 🚀 User Guidance & Usage

### 1. Launching the Application

Run the entry point script to start the interactive shell and background scheduler:

```bash
python main.py
```

Upon launch, you will be greeted by the welcome banner and prompt:

```text
==================================================
  Welcome to Alarm Clock CLI v1.0
  Type 'help' for a list of commands.
==================================================
> 
```

### 2. Available Commands

| Command | Syntax / Example | Description |
| :--- | :--- | :--- |
| `add` | `add` | Interactively create a new alarm (prompts for time, label, and repeat days). |
| `list` | `list` | Displays all configured alarms in a formatted ASCII table. |
| `edit` | `edit` or `edit <ID>` | Modify parameters of an existing alarm. |
| `delete` | `delete` or `delete <ID>` | Remove an alarm by its ID (requires confirmation). |
| `enable` | `enable` or `enable <ID>` | Enable an alarm so it participates in background scheduling. |
| `disable` | `disable` or `disable <ID>` | Disable an alarm without deleting it. |
| `snooze` | `snooze` or `snooze <ID>` | Snooze a currently ringing alarm for 5 minutes. |
| `stop` | `stop` or `stop <ID>` | Stop a currently ringing alarm and return it to IDLE. |
| `help` | `help` | Show available commands and usage instructions. |
| `exit` | `exit` | Stop the scheduler and quit the application cleanly. |

---

### 3. Step-by-Step Usage Examples

#### Creating an Alarm (`add`)
```text
> add
Time (HH:MM): 07:30
Label (Enter for 'Alarm'): Morning Workout
Repeat days (e.g. Mon, Wed, Fri) or Enter for one-time: Mon, Wed, Fri
Alarm 1 added successfully.
```

#### Listing Alarms (`list`)
```text
> list
+------+--------+----------------------+---------------------------+------------+
| ID   | Time   | Label                | Repeat                    | Status     |
+------+--------+----------------------+---------------------------+------------+
| 1    | 07:30  | Morning Workout      | Mon, Wed, Fri             | Enabled    |
+------+--------+----------------------+---------------------------+------------+
```

#### Alarm Alert Banner & Response (`stop` / `snooze`)
When system time matches an active alarm's time and day, the background scheduler outputs an alert banner:

```text
==================================================
  *** ALARM RINGING ***
  ID:    1
  Label: Morning Workout
  Time:  07:30
==================================================
  Type 'stop 1' or 'snooze 1' to respond.
==================================================
> stop 1
Alarm 1 stopped.
```

You can also snooze the alarm:
```text
> snooze 1
Alarm 1 snoozed for 5 minutes.
```

#### Disabling and Enabling Alarms (`disable` / `enable`)
```text
> disable 1
Alarm 1 disabled.

> enable 1
Alarm 1 enabled.
```

---

## 🧪 Running Unit Tests

The test suite consists of 197 tests covering model state transitions, validator logic, in-memory management, CLI interactive handlers, and scheduler tick timing.

### Run with `unittest` (Standard Library)
```bash
python -m unittest discover -s tests -v
```

### Run with `pytest`
```bash
python -m pytest tests/ -v
```

### Test Coverage Breakdown
- `test_validator.py`: Constants importability, day mapping structure, and input validators (time, ID, repeat days).
- `test_alarm.py`: Alarm instantiation, state transitions (IDLE, RINGING, SNOOZED), trigger checks, and next occurrence calculation.
- `test_manager.py`: AlarmManager CRUD operations, list sorting, enable/disable status toggles, and collection queries.
- `test_cli.py`: Interactive prompt handling, command parsing, inline argument dispatch, table rendering, and error handling.
- `test_scheduler.py`: Background tick thread execution, minute boundary resets, one-time alarm auto-disable, and snooze re-evaluation.

---

## 📄 Development Phases Summary

- **Phase 1: Project Setup & Constants** ✅ Centralized `config/constants.py`, package structure, and acceptance tests.
- **Phase 2: Data Models & Validation** ✅ Enums, `Alarm` domain class, and stateless validator module.
- **Phase 3: Alarm Manager (Data Layer)** ✅ In-memory repository pattern for full CRUD and collection filters.
- **Phase 4: CLI Interface Layer** ✅ Interactive REPL loop, prompt handlers, and formatted ASCII table output.
- **Phase 5: Background Scheduler Thread** ✅ 1-second daemon thread, tick calculation, terminal audio bell, and alert banner.
- **Phase 6: Advanced Workflow Integration** ✅ Snooze re-evaluations, inline command syntax support (`stop 1`, `snooze 1`), and automatic status updates.
- **Phase 7: Full Integration & Edge Cases** ✅ Clean bootstrap wiring in `main.py` and comprehensive test coverage.

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
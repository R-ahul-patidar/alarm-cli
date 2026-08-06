# Product Requirements Document (PRD)
# Alarm Clock CLI Application

**Version:** 1.0  
**Date:** 2026-08-06  
**Status:** Draft  

---

## Table of Contents

1. [Overview](#1-overview)
2. [Objectives](#2-objectives)
3. [Technical Requirements](#3-technical-requirements)
4. [Functional Requirements](#4-functional-requirements)
   - 4.1 [Add Alarm](#41-add-alarm)
   - 4.2 [Edit Alarm](#42-edit-alarm)
   - 4.3 [Delete Alarm](#43-delete-alarm)
   - 4.4 [List Alarms](#44-list-alarms)
   - 4.5 [Enable / Disable Alarm](#45-enable--disable-alarm)
   - 4.6 [Alarm Trigger](#46-alarm-trigger)
   - 4.7 [Snooze Alarm](#47-snooze-alarm)
   - 4.8 [Stop Alarm](#48-stop-alarm)
5. [Alarm Repeat Configuration](#5-alarm-repeat-configuration)
6. [Input Validation](#6-input-validation)
7. [Alarm Behavior Rules](#7-alarm-behavior-rules)
8. [CLI Commands Reference](#8-cli-commands-reference)
9. [Non-Functional Requirements](#9-non-functional-requirements)
10. [Testing Requirements](#10-testing-requirements)
11. [Project Structure](#11-project-structure)
12. [Assumptions & Constraints](#12-assumptions--constraints)

---

## 1. Overview

The **Alarm Clock CLI Application** is a Python-based, terminal-only tool that enables users to create, manage, and trigger time-based alarms. It operates entirely within the command line interface with no graphical interface, no external database, and no persistent file storage. All alarm data resides **in-memory** for the duration of the application session.

---

## 2. Objectives

- Provide a lightweight, fully terminal-based alarm management experience.
- Support flexible repeat scheduling (specific weekdays or daily).
- Enable real-time alarm triggering based on system time.
- Support snooze and stop interactions for active alarms.
- Maintain a clean, modular, and testable codebase following Python best practices.

---

## 3. Technical Requirements

| Requirement        | Specification                          |
|--------------------|----------------------------------------|
| Language           | Python 3.x                             |
| Interface          | Command Line Interface (CLI) only      |
| Storage            | In-memory only (no DB or file I/O)     |
| Time Format        | 24-hour format (HH:MM)                 |
| Alarm Precision    | Minute-level scheduling                |
| Code Style         | PEP 8 compliant                        |
| Design             | Object-oriented, modular architecture  |
| Tests              | Unit tests for all major functionality |

---

## 4. Functional Requirements

### 4.1 Add Alarm

Users must be able to create a new alarm by providing the following details:

| Field    | Type   | Required | Default       | Description                              |
|----------|--------|----------|---------------|------------------------------------------|
| time     | HH:MM  | Yes      | -             | The time the alarm should trigger        |
| label    | String | No       | "Alarm"       | A descriptive name for the alarm         |
| repeat   | List   | No       | One-time only | Days of the week the alarm should repeat |
| status   | Bool   | No       | Enabled       | Whether the alarm is active              |

- Each alarm must be assigned a **unique identifier (ID)** automatically upon creation.
- IDs must be sequential integers or UUIDs and must be unique across all alarms in the session.

**Example Alarm:**

```
ID:     1
Time:   07:30
Label:  Gym
Repeat: Mon, Wed, Fri
Status: Enabled
```

---

### 4.2 Edit Alarm

Users must be able to modify any field of an existing alarm using its unique ID.

**Editable Fields:**

- Time (HH:MM)
- Label (string)
- Repeat days (list of weekdays)
- Status (Enabled / Disabled)

**Behavior:**
- The system must validate the alarm ID before allowing any edits.
- After editing, the alarm next scheduled occurrence must be recalculated based on the updated values.
- Editing an alarm that is currently ringing must not cause undefined behavior.

---

### 4.3 Delete Alarm

Users must be able to permanently remove an alarm from memory using its unique ID.

**Behavior:**
- Validate the alarm ID before deletion.
- If the alarm is **currently ringing**, it must be **stopped immediately** upon deletion.
- Once deleted, the alarm cannot be recovered (no undo).
- Deletion must remove the alarm from all internal data structures.

---

### 4.4 List Alarms

The application must display all configured alarms in a **readable tabular format**.

**Displayed Fields:**

| Column      | Description                       |
|-------------|-----------------------------------|
| ID          | Unique alarm identifier           |
| Time        | Alarm time in HH:MM format        |
| Label       | Alarm label/name                  |
| Repeat Days | Scheduled repeat days or "Once"   |
| Status      | Enabled or Disabled               |

**Behavior:**
- If no alarms exist, display an appropriate message (e.g., "No alarms configured.").
- Output must be cleanly formatted and easy to read in a terminal.

---

### 4.5 Enable / Disable Alarm

Users must be able to toggle the active state of any alarm without deleting it.

**Behavior:**

| State    | Participates in Scheduling | Can Trigger |
|----------|---------------------------|-------------|
| Enabled  | Yes                        | Yes         |
| Disabled | No                         | No          |

- Must validate the alarm ID before toggling.
- A disabled alarm must **never trigger** until re-enabled.
- Enabling or disabling an alarm must provide a confirmation message.

---

### 4.6 Alarm Trigger

The scheduler must continuously monitor the system clock and trigger alarms when the current system time matches an enabled alarm configured time and repeat schedule.

**Behavior:**
- Only **enabled** alarms participate in trigger evaluation.
- All alarms whose time matches the current minute must trigger **simultaneously and independently**.
- The trigger must initiate an audible or visual alert in the terminal.
- The repeat schedule determines if the alarm triggers on the current day.
- If an alarm has no repeat days (one-time alarm) and it has already triggered, it should not repeat.

---

### 4.7 Snooze Alarm

While an alarm is actively ringing, the user must be able to snooze it.

**Behavior:**
- Default snooze duration: **5 minutes**
- Snoozing postpones **only the current occurrence** by the snooze duration.
- Future scheduled occurrences (based on repeat days) are **not affected**.
- The alarm should resume ringing after the snooze period elapses.
- Snooze must only be available for alarms that are currently ringing.

---

### 4.8 Stop Alarm

The user must be able to stop a currently ringing alarm.

**Behavior:**
- Stopping terminates the current ringing **immediately**.
- The alarm remains in the system (not deleted) unless the user explicitly deletes it.
- The alarm will ring again at its next scheduled occurrence (if repeat is configured).
- Must validate that the alarm is currently ringing before attempting to stop.

---

## 5. Alarm Repeat Configuration

Each alarm supports a configurable **repeat schedule** based on days of the week.

### Supported Day Values

| Full Name | Short Code |
|-----------|------------|
| Monday    | Mon        |
| Tuesday   | Tue        |
| Wednesday | Wed        |
| Thursday  | Thu        |
| Friday    | Fri        |
| Saturday  | Sat        |
| Sunday    | Sun        |

### Repeat Examples

| Config                                  | Description                         |
|-----------------------------------------|-------------------------------------|
| Mon                                     | Every Monday only                   |
| Mon, Wed, Fri                           | Every Monday, Wednesday, and Friday |
| Sat, Sun                                | Every Saturday and Sunday           |
| Mon, Tue, Wed, Thu, Fri, Sat, Sun       | Every day                           |
| (none)                                  | One-time alarm, triggers once       |

### Scheduling Logic

- If today is a valid repeat day and the alarm time **has not yet passed**, it will trigger today.
- If today is a valid repeat day but the alarm time **has already passed**, it will trigger on the **next valid repeat day**.
- If the alarm has no repeat days and the time has passed, it will **not trigger again**.

---

## 6. Input Validation

All user inputs must be validated before any operation is performed.

### 6.1 Time Validation

| Rule         | Details                                |
|--------------|----------------------------------------|
| Format       | Must match HH:MM exactly              |
| Hour range   | 00 to 23 (inclusive)                   |
| Minute range | 00 to 59 (inclusive)                   |
| Type         | Digits only; no letters or symbols     |
| Empty        | Rejected                               |

**Invalid Examples:**

```
25:00   -> Hour out of range
12:65   -> Minute out of range
abc     -> Non-numeric input
7pm     -> Wrong format
(empty) -> Empty input not allowed
```

---

### 6.2 Alarm ID Validation

The following operations require a valid, existing alarm ID:

- edit
- delete
- enable
- disable
- snooze
- stop

**Rules:**
- The ID must be a valid integer (or UUID, depending on implementation).
- The ID must correspond to an alarm that currently exists in memory.
- If the ID is invalid or not found, an appropriate error message must be shown.

---

### 6.3 Repeat Day Validation

- Only the seven valid weekday names (or their short codes) are accepted.
- Input must not be empty if the repeat option is provided.
- Duplicate days within the same alarm should be ignored or flagged.

**Invalid Examples:**

```
Funday  -> Not a valid weekday
123     -> Not a valid day name
(empty) -> Empty repeat list when prompted
```

---

## 7. Alarm Behavior Rules

| Rule                                          | Description                                                             |
|-----------------------------------------------|-------------------------------------------------------------------------|
| Only enabled alarms trigger                   | Disabled alarms must never ring under any condition                     |
| Multiple alarms at the same time              | All matching enabled alarms must trigger simultaneously and independently|
| Edit recalculates next occurrence             | After editing, the next trigger time must be updated accordingly        |
| Deleting a ringing alarm stops it immediately | The ring must cease at the moment of deletion                           |
| Snooze affects only the current occurrence    | Repeat-based future occurrences are unchanged                           |
| In-memory only                                | All alarm data is lost when the application exits                       |
| One-time alarms expire after triggering       | They do not re-trigger unless re-added or repeat days are configured    |

---

## 8. CLI Commands Reference

The application must support the following commands at the interactive prompt:

| Command | Description                                             |
|---------|---------------------------------------------------------|
| add     | Create a new alarm with time, label, repeat, and status |
| edit    | Modify an existing alarm by ID                          |
| delete  | Remove an alarm permanently by ID                       |
| list    | Display all configured alarms in tabular format         |
| enable  | Enable a specific alarm by ID                           |
| disable | Disable a specific alarm by ID                          |
| snooze  | Snooze a currently ringing alarm by ID                  |
| stop    | Stop a currently ringing alarm by ID                    |
| help    | Display a list of all available commands with usage     |
| exit    | Quit the application                                    |

---

## 9. Non-Functional Requirements

| Category               | Requirement                                                                  |
|------------------------|------------------------------------------------------------------------------|
| Modularity             | Code must be organized into clearly separated modules                        |
| Separation of Concerns | CLI, scheduler, alarm management, and validation must be in separate layers  |
| Object-Oriented Design | Use classes to model alarms and related entities                             |
| Error Handling         | Meaningful, user-friendly error messages for all invalid inputs              |
| PEP 8 Compliance       | All code must follow PEP 8 style guidelines                                  |
| Readability            | Code must be well-commented and easy to maintain                             |
| Testability            | All major components must be independently testable with unit tests          |
| Performance            | The scheduler must not block or freeze the CLI during alarm monitoring       |

---

## 10. Testing Requirements

Unit tests must cover all major functionality.

### Core Functionality Tests

| Test Case                   | Description                                                     |
|-----------------------------|-----------------------------------------------------------------|
| Add alarm                   | Verify alarm is created with correct fields and unique ID       |
| Edit alarm                  | Verify fields update correctly and next occurrence recalculates |
| Delete alarm                | Verify alarm is removed from memory                             |
| Delete ringing alarm        | Verify alarm stops immediately upon deletion                    |
| List alarms                 | Verify tabular output matches stored alarm data                 |
| Enable alarm                | Verify alarm status changes to Enabled                          |
| Disable alarm               | Verify alarm status changes to Disabled                         |
| Snooze alarm                | Verify snooze postpones current occurrence by 5 minutes         |
| Stop alarm                  | Verify ringing alarm stops immediately                          |

### Scheduling & Trigger Tests

| Test Case                        | Description                                                |
|----------------------------------|------------------------------------------------------------|
| Alarm trigger logic              | Verify alarm triggers when time and day match              |
| Next occurrence calculation      | Verify next trigger date is correctly computed             |
| Multiple alarms at same time     | Verify all matching alarms trigger independently           |
| Disabled alarm does not trigger  | Verify disabled alarm is never triggered                   |
| One-time alarm does not repeat   | Verify alarm with no repeat days does not trigger again    |

### Validation Tests

| Test Case                           | Description                                                   |
|-------------------------------------|---------------------------------------------------------------|
| Time validation - valid input       | Verify 07:30, 00:00, 23:59 are accepted                       |
| Time validation - invalid format    | Verify abc, 7pm, 25:00, 12:65 are rejected                    |
| Time validation - empty input       | Verify empty string is rejected                               |
| Alarm ID validation - valid ID      | Verify operations succeed with a valid existing ID            |
| Alarm ID validation - invalid ID    | Verify error is shown for non-existent or malformed ID        |
| Repeat day validation - valid days  | Verify Mon, Friday, Sat Sun are accepted                      |
| Repeat day validation - invalid days| Verify Funday, 123, empty are rejected                        |

### Edge Case & Error Handling Tests

| Test Case                           | Description                                                   |
|-------------------------------------|---------------------------------------------------------------|
| Add alarm at midnight (00:00)       | Verify edge-case time is handled correctly                    |
| Snooze past midnight                | Verify snooze correctly wraps to next day if needed           |
| Edit non-existent alarm             | Verify error message is shown                                 |
| Delete non-existent alarm           | Verify error message is shown                                 |
| Stop alarm that is not ringing      | Verify appropriate error or warning message                   |
| Snooze alarm that is not ringing    | Verify appropriate error or warning message                   |
| No alarms in list                   | Verify "No alarms configured." message is displayed           |

---

## 11. Project Structure

The following modular project structure is recommended:

```
alarm-cli/
+-- main.py                  # Entry point; starts the CLI loop
+-- prd.md                   # This document
+-- alarm/
¦   +-- __init__.py
¦   +-- alarm.py             # Alarm model/class definition
¦   +-- manager.py           # AlarmManager: add, edit, delete, list operations
¦   +-- scheduler.py         # Background scheduler that monitors system time
¦   +-- validator.py         # Input validation functions
+-- cli/
¦   +-- __init__.py
¦   +-- interface.py         # CLI command parsing and user interaction
+-- tests/
    +-- __init__.py
    +-- test_alarm.py        # Tests for Alarm model
    +-- test_manager.py      # Tests for AlarmManager
    +-- test_scheduler.py    # Tests for scheduling and trigger logic
    +-- test_validator.py    # Tests for all input validation
    +-- test_cli.py          # Tests for CLI command handling
```

---

## 12. Assumptions & Constraints

| Item                | Detail                                                                  |
|---------------------|-------------------------------------------------------------------------|
| Runtime environment | Runs as a foreground CLI process in a standard terminal                 |
| Time source         | System clock is used for all scheduling; no NTP or external sync       |
| Alarm precision     | Minute-level only; seconds are not considered for scheduling            |
| Persistence         | No file, database, or cloud persistence; all data is session-only      |
| User interface      | Terminal/CLI only; no GUI, web interface, or notifications API          |
| Concurrent alarms   | Multiple alarms can coexist and trigger at the same minute             |
| Snooze duration     | Fixed at 5 minutes (not user-configurable in v1.0)                     |
| Platform            | Python 3.x on any OS with a compatible terminal                        |
| Dependencies        | Minimal external libraries; prefer Python standard library             |

---

*End of PRD - Alarm Clock CLI Application v1.0*

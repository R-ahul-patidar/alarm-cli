"""
main.py
=======
Entry point for the Alarm Clock CLI application.

Bootstrap order
---------------
1. Instantiate AlarmManager  (in-memory alarm store).
2. Instantiate AlarmScheduler  (background trigger engine).
3. Instantiate CLIInterface  (interactive command loop).
4. Start the scheduler thread.
5. Run the CLI loop (blocks until the user types 'exit' or Ctrl-C).
6. Stop the scheduler cleanly on exit (finally block).
"""

from alarm.manager import AlarmManager
from alarm.scheduler import AlarmScheduler
from cli.interface import CLIInterface


def main() -> None:
    """Bootstrap and launch the Alarm Clock CLI application."""
    manager   = AlarmManager()
    scheduler = AlarmScheduler(manager)
    cli       = CLIInterface(manager, scheduler)

    scheduler.start()
    try:
        cli.run()
    finally:
        scheduler.stop()


if __name__ == "__main__":
    main()

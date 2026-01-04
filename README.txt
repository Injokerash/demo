Python Calendar Application
===========================

This repository now hosts a small interactive calendar utility written in Python.

Quick Start
-----------

1. Ensure Python 3.10+ is installed.
2. Run the application:

       python3 -m calendar_app.cli

   Optional arguments:

   - `--year YEAR` and `--month MONTH` to start on a specific month.
   - `--week-start DAY` to choose the first weekday (e.g. `sunday`).

3. Use the interactive commands printed on startup to navigate through months
   and years.

Running Tests
-------------

The project uses the standard library `unittest` test suite. Execute:

    python3 -m unittest discover -s tests

Project Structure
-----------------

- `calendar_app/core.py` contains the stateful navigation logic with validation.
- `calendar_app/cli.py` implements the interactive interface.
- `tests/` hosts unit tests that guard the month navigation behaviour.

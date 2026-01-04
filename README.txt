# Calendar Application

This repository hosts a lightweight command-line calendar tool implemented in Python.
The application depends exclusively on the standard library, so it works out of the
box on any modern Python 3 interpreter.

## Features
- Render a text calendar for any month while choosing the week start day.
- Display a full-year view with customizable weekday alignment.
- Inspect details for a specific date, including ISO week and day-of-year values.
- Print a sequence of consecutive monthly calendars (useful for planning windows).

## Getting Started
1. Ensure Python 3.8 or newer is available.
2. Run the application with one of the commands below:

```bash
python calendar_app.py show 2024 5
python calendar_app.py year 2025
python calendar_app.py day-info 2024 5 28
python calendar_app.py sequence 2024 11 --count 6 --first-weekday monday
```

### Commands
- `show YEAR MONTH [--first-weekday WEEKDAY]`  
  Display a single month (e.g., `python calendar_app.py show 2024 7`).
- `year YEAR [--first-weekday WEEKDAY]`  
  Render the complete calendar for the supplied year.
- `day-info YEAR MONTH DAY`  
  Output granular information about a particular date.
- `sequence YEAR MONTH [--count N] [--first-weekday WEEKDAY]`  
  Render consecutive months, defaulting to a three-month window.

`--first-weekday` accepts names (`monday`, `sun`) or their numeric representation
(`0` for Monday through `6` for Sunday).

## Development Notes
- No external packages are required; `requirements.txt` is intentionally omitted.
- The CLI is designed for programmatic reuse via `calendar_app.main()`.
- Tests are not bundled; add unit coverage before extending the feature set.

## License
This project inherits the license of the upstream repository. Consult the repo's
history or GitHub metadata for details.

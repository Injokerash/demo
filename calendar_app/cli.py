"""Command-line interface for the calendar application."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from typing import Iterable, List, TextIO
import calendar

from .core import CalendarNavigator


HELP_TEXT = """\
Commands:
  n, next [count]     Move forward by one month (or `count` months)
  p, prev [count]     Move backward by one month (or `count` months)
  y, year <offset>    Move forward/backward by `offset` years
  g, goto <y> <m>     Jump to a specific year/month (1-12)
  t, today            Jump to the current month
  s, show             Re-render the current month
  ?, help             Show this help text
  q, quit, exit       Leave the application
"""


class CalendarCLI:
    """Interactive command loop that renders calendar months."""

    def __init__(
        self,
        navigator: CalendarNavigator,
        *,
        stream: TextIO | None = None,
        first_weekday: int = calendar.MONDAY,
    ) -> None:
        self._navigator = navigator
        self._stream = stream or sys.stdout
        self._first_weekday = first_weekday
        self._calendar = calendar.TextCalendar(firstweekday=first_weekday)
        self._today = date.today()

    def run(self) -> int:
        """Start the interactive loop."""
        self._write_line("Interactive calendar. Type '?' for help, 'q' to quit.")
        self._render_current_month()
        while True:
            try:
                command = input("calendar> ").strip()
            except (KeyboardInterrupt, EOFError):
                self._write_line("\nExiting calendar.")
                return 0

            if not command:
                self._render_current_month()
                continue

            if not self._dispatch(command):
                return 0
        return 0

    def _dispatch(self, raw_command: str) -> bool:
        parts = raw_command.split()
        verb = parts[0].lower()
        args = parts[1:]

        if verb in {"q", "quit", "exit"}:
            self._write_line("Goodbye.")
            return False
        if verb in {"?", "help"}:
            self._write_line(HELP_TEXT.rstrip())
            return True
        if verb in {"s", "show"}:
            self._render_current_month()
            return True
        if verb in {"t", "today"}:
            self._navigator.set_month(self._today.year, self._today.month)
            self._render_current_month()
            return True
        if verb in {"n", "next"}:
            count = self._parse_optional_int(args, default=1)
            return self._shift_month(count)
        if verb in {"p", "prev", "previous"}:
            count = self._parse_optional_int(args, default=1)
            return self._shift_month(-count)
        if verb in {"y", "year"}:
            if not args:
                self._write_line("Usage: year <offset>")
                return True
            offset = self._parse_int(args[0])
            if offset is None:
                return True
            try:
                self._navigator.move_year(offset)
            except ValueError as exc:
                self._write_line(f"Error: {exc}")
                return True
            self._render_current_month()
            return True
        if verb in {"g", "goto"}:
            return self._goto(args)

        self._write_line(f"Unknown command: {verb}. Type '?' for help.")
        return True

    def _shift_month(self, offset: int) -> bool:
        try:
            self._navigator.move_month(offset)
        except ValueError as exc:
            self._write_line(f"Error: {exc}")
            return True
        self._render_current_month()
        return True

    def _goto(self, args: List[str]) -> bool:
        if not args:
            self._write_line("Usage: goto <year> <month>")
            return True

        if len(args) == 1:
            arg = args[0]
            if "-" in arg:
                parts = arg.split("-")
            elif "/" in arg:
                parts = arg.split("/")
            else:
                self._write_line("Usage: goto <year> <month>")
                return True
        else:
            parts = args

        if len(parts) != 2:
            self._write_line("Usage: goto <year> <month>")
            return True

        year = self._parse_int(parts[0])
        month = self._parse_int(parts[1])
        if year is None or month is None:
            return True

        try:
            self._navigator.set_month(year, month)
        except ValueError as exc:
            self._write_line(f"Error: {exc}")
            return True
        self._render_current_month()
        return True

    def _render_current_month(self) -> None:
        current = self._navigator.current_month
        output = self._calendar.formatmonth(current.year, current.month)
        self._write_line(output.rstrip())
        if (
            current.year == self._today.year
            and current.month == self._today.month
        ):
            self._write_line(f"Today: {self._today.strftime('%A, %B %d, %Y')}")

    def _write_line(self, message: str) -> None:
        print(message, file=self._stream)

    def _parse_optional_int(self, args: List[str], *, default: int) -> int:
        if not args:
            return default
        value = self._parse_int(args[0])
        return default if value is None else value

    def _parse_int(self, value: str) -> int | None:
        try:
            return int(value, 10)
        except ValueError:
            self._write_line(f"Invalid integer: {value}")
            return None

def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Interactive calendar application.")
    parser.add_argument(
        "-y",
        "--year",
        type=int,
        help="Start the calendar on the given year.",
    )
    parser.add_argument(
        "-m",
        "--month",
        type=int,
        help="Start the calendar on the given month.",
    )
    parser.add_argument(
        "--week-start",
        choices=[name.lower() for name in calendar.day_name],
        default=calendar.day_name[calendar.MONDAY].lower(),
        help="Day of week to start the calendar (default: Monday).",
    )
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    first_weekday = _weekday_from_name(args.week_start)
    navigator = CalendarNavigator(year=args.year, month=args.month)
    cli = CalendarCLI(navigator, first_weekday=first_weekday)
    return cli.run()


def _weekday_from_name(name: str) -> int:
    lowered = name.lower()
    for index, day_name in enumerate(calendar.day_name):
        if day_name.lower() == lowered:
            return index
    raise ValueError(f"Unsupported weekday name: {name}")


if __name__ == "__main__":
    raise SystemExit(main())

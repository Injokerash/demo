#!/usr/bin/env python3
"""Command-line calendar utility with multiple display modes.

This module exposes a `main` entry point that allows users to:

* Render a monthly calendar for a specific year and month.
* Render a full year view.
* Inspect detailed information about a specific date.
* Display a sequence of upcoming months starting from a target month.

The implementation relies entirely on Python's standard library so it can run
in resource-constrained or network-isolated environments without additional
dependencies.
"""

from __future__ import annotations

import argparse
import calendar
from dataclasses import dataclass
from datetime import date
from typing import Callable, Iterator, Sequence


# Calendar uses Monday as 0 and Sunday as 6; extend aliases for convenience.
_WEEKDAY_ALIASES = {
    "mon": calendar.MONDAY,
    "monday": calendar.MONDAY,
    "0": calendar.MONDAY,
    "tue": calendar.TUESDAY,
    "tuesday": calendar.TUESDAY,
    "1": calendar.TUESDAY,
    "wed": calendar.WEDNESDAY,
    "wednesday": calendar.WEDNESDAY,
    "2": calendar.WEDNESDAY,
    "thu": calendar.THURSDAY,
    "thursday": calendar.THURSDAY,
    "3": calendar.THURSDAY,
    "fri": calendar.FRIDAY,
    "friday": calendar.FRIDAY,
    "4": calendar.FRIDAY,
    "sat": calendar.SATURDAY,
    "saturday": calendar.SATURDAY,
    "5": calendar.SATURDAY,
    "sun": calendar.SUNDAY,
    "sunday": calendar.SUNDAY,
    "6": calendar.SUNDAY,
}


def parse_year(value: str) -> int:
    """Parse a calendar year in the inclusive range [1, 9999]."""
    year = int(value)
    if not (1 <= year <= 9999):
        raise argparse.ArgumentTypeError("year must be between 1 and 9999")
    return year


def parse_month(value: str) -> int:
    """Parse a month number in the inclusive range [1, 12]."""
    month = int(value)
    if not (1 <= month <= 12):
        raise argparse.ArgumentTypeError("month must be between 1 and 12")
    return month


def parse_positive_int(name: str, minimum: int = 1) -> Callable[[str], int]:
    """Create an argparse parser for integers with a configurable lower bound."""

    def _inner(value: str) -> int:
        try:
            parsed = int(value)
        except ValueError as exc:  # pragma: no cover - defensive guard
            raise argparse.ArgumentTypeError(f"{name} must be an integer") from exc
        if parsed < minimum:
            raise argparse.ArgumentTypeError(f"{name} must be >= {minimum}")
        return parsed

    return _inner


def parse_weekday(value: str) -> int:
    """Translate user-provided weekday strings into calendar constants."""
    key = value.strip().lower()
    try:
        return _WEEKDAY_ALIASES[key]
    except KeyError as exc:
        options = ", ".join(sorted(set(_WEEKDAY_ALIASES)))
        raise argparse.ArgumentTypeError(
            f"invalid weekday '{value}'. Choose from: {options}"
        ) from exc


def format_month(year: int, month: int, first_weekday: int) -> str:
    """Return a text calendar for a specific month."""
    renderer = calendar.TextCalendar(firstweekday=first_weekday)
    return renderer.formatmonth(year, month)


def format_year(year: int, first_weekday: int) -> str:
    """Return a text calendar covering the entire year."""
    renderer = calendar.TextCalendar(firstweekday=first_weekday)
    return renderer.formatyear(year, m=3)


def iter_months(year: int, month: int, count: int) -> Iterator[tuple[int, int]]:
    """Yield (year, month) pairs beginning at (year, month) for count months."""
    current_year, current_month = year, month
    for _ in range(count):
        yield current_year, current_month
        if current_month == 12:
            current_year += 1
            current_month = 1
        else:
            current_month += 1


def format_month_sequence(
    year: int, month: int, count: int, first_weekday: int
) -> str:
    """Return text calendars for a sequence of consecutive months."""
    renderer = calendar.TextCalendar(firstweekday=first_weekday)
    formatted_months = [
        renderer.formatmonth(yr, mnth).rstrip()
        for yr, mnth in iter_months(year, month, count)
    ]
    return "\n\n".join(formatted_months)


@dataclass(frozen=True)
class DateSummary:
    """Structured information about a given calendar day."""

    date: date
    weekday_name: str
    iso_week: int
    iso_year: int
    iso_weekday: int
    day_of_year: int
    is_weekend: bool
    is_leap_year: bool

    def to_lines(self) -> Sequence[str]:
        """Render the summary to user-friendly text lines."""
        return [
            f"Date: {self.date.isoformat()}",
            f"Weekday: {self.weekday_name} (ISO {self.iso_weekday})",
            f"Day of year: {self.day_of_year}",
            f"ISO week: {self.iso_week} of {self.iso_year}",
            f"Weekend: {'yes' if self.is_weekend else 'no'}",
            f"Leap year: {'yes' if self.is_leap_year else 'no'}",
        ]


def build_date_summary(year: int, month: int, day: int) -> DateSummary:
    """Generate a descriptive summary for a specific date."""
    target = date(year, month, day)
    iso_year, iso_week, iso_weekday = target.isocalendar()
    weekday_name = calendar.day_name[target.weekday()]
    is_weekend = target.weekday() >= calendar.SATURDAY
    return DateSummary(
        date=target,
        weekday_name=weekday_name,
        iso_week=iso_week,
        iso_year=iso_year,
        iso_weekday=iso_weekday,
        day_of_year=target.timetuple().tm_yday,
        is_weekend=is_weekend,
        is_leap_year=calendar.isleap(year),
    )


def _configure_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Display calendars and inspect date details.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.set_defaults(func=None)

    subparsers = parser.add_subparsers(
        title="commands", dest="command", metavar="<command>"
    )

    month_parser = subparsers.add_parser(
        "show",
        help="Display a single month calendar",
    )
    month_parser.add_argument("year", type=parse_year, help="Target year (1-9999)")
    month_parser.add_argument("month", type=parse_month, help="Target month (1-12)")
    month_parser.add_argument(
        "--first-weekday",
        default=calendar.SUNDAY,
        type=parse_weekday,
        help="First column weekday (e.g. monday, sun, 2)",
    )
    month_parser.set_defaults(func=_execute_show)

    year_parser = subparsers.add_parser(
        "year",
        help="Display a full year calendar",
    )
    year_parser.add_argument("year", type=parse_year, help="Target year (1-9999)")
    year_parser.add_argument(
        "--first-weekday",
        default=calendar.SUNDAY,
        type=parse_weekday,
        help="First column weekday (e.g. monday, sun, 2)",
    )
    year_parser.set_defaults(func=_execute_year)

    detail_parser = subparsers.add_parser(
        "day-info",
        help="Show detailed information about a specific date",
    )
    detail_parser.add_argument("year", type=parse_year, help="Year component")
    detail_parser.add_argument("month", type=parse_month, help="Month component")
    detail_parser.add_argument(
        "day",
        type=parse_positive_int("day", minimum=1),
        help="Day component (validated against the month)",
    )
    detail_parser.set_defaults(func=_execute_day_info)

    sequence_parser = subparsers.add_parser(
        "sequence",
        help="Display consecutive months starting from a given date",
    )
    sequence_parser.add_argument("year", type=parse_year, help="Start year")
    sequence_parser.add_argument("month", type=parse_month, help="Start month")
    sequence_parser.add_argument(
        "--count",
        default=3,
        type=parse_positive_int("count", minimum=1),
        help="Number of months to display (default: 3)",
    )
    sequence_parser.add_argument(
        "--first-weekday",
        default=calendar.SUNDAY,
        type=parse_weekday,
        help="First column weekday (e.g. monday, sun, 2)",
    )
    sequence_parser.set_defaults(func=_execute_sequence)

    return parser


def _execute_show(args: argparse.Namespace) -> None:
    output = format_month(args.year, args.month, args.first_weekday)
    print(output.rstrip())


def _execute_year(args: argparse.Namespace) -> None:
    output = format_year(args.year, args.first_weekday)
    print(output.rstrip())


def _execute_day_info(args: argparse.Namespace) -> None:
    summary = build_date_summary(args.year, args.month, args.day)
    for line in summary.to_lines():
        print(line)


def _execute_sequence(args: argparse.Namespace) -> None:
    output = format_month_sequence(
        args.year, args.month, args.count, args.first_weekday
    )
    print(output)


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for command-line execution."""
    parser = _configure_parser()
    args = parser.parse_args(argv)
    if args.func is None:
        parser.print_help()
        return 1
    try:
        args.func(args)
        return 0
    except ValueError as exc:
        parser.error(str(exc))
        return 2


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())

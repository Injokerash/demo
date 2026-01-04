"""Core calendar navigation logic used by the CLI application."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable, List, Tuple
import calendar


MIN_YEAR = 1
MAX_YEAR = 9999


@dataclass(frozen=True)
class Month:
    """Immutable representation of a calendar month."""

    year: int
    month: int

    def as_tuple(self) -> Tuple[int, int]:
        """Return the `(year, month)` pair."""
        return self.year, self.month


class CalendarNavigator:
    """Stateful helper that tracks and mutates the active calendar month."""

    def __init__(self, year: int | None = None, month: int | None = None) -> None:
        today = date.today()
        target_year = today.year if year is None else year
        target_month = today.month if month is None else month
        self._validate_month(target_year, target_month)
        self._current = Month(year=target_year, month=target_month)

    @staticmethod
    def _validate_month(year: int, month: int) -> None:
        CalendarNavigator._validate_static(year, month)

    @property
    def current_month(self) -> Month:
        """Return the current month."""
        return self._current

    def move_month(self, offset: int) -> Month:
        """Shift the current month by ``offset`` months and return the new month."""
        if offset == 0:
            return self._current

        index = self._to_index(self._current.year, self._current.month)
        index += offset
        if index < 0 or index > self._to_index(MAX_YEAR, 12):
            raise ValueError("Requested month is out of supported range")

        next_year, next_month = self._from_index(index)
        self._current = Month(year=next_year, month=next_month)
        return self._current

    def move_year(self, offset: int) -> Month:
        """Shift the current month by ``offset`` years while keeping the month."""
        if offset == 0:
            return self._current

        target_year = self._current.year + offset
        self._validate_month(target_year, self._current.month)
        self._current = Month(year=target_year, month=self._current.month)
        return self._current

    def set_month(self, year: int, month: int) -> Month:
        """Set the active month explicitly."""
        self._validate_month(year, month)
        self._current = Month(year=year, month=month)
        return self._current

    def iter_weeks(self, *, first_weekday: int = calendar.MONDAY) -> Iterable[List[int]]:
        """Yield the weeks for the current month as lists of day numbers.

        The ``first_weekday`` parameter mirrors the ``calendar.Calendar`` option and
        defaults to Monday.
        """
        cal = calendar.Calendar(firstweekday=first_weekday)
        return cal.monthdayscalendar(self._current.year, self._current.month)

    @staticmethod
    def _to_index(year: int, month: int) -> int:
        CalendarNavigator._validate_static(year, month)
        return (year - 1) * 12 + (month - 1)

    @staticmethod
    def _from_index(index: int) -> Tuple[int, int]:
        year = index // 12 + 1
        month = index % 12 + 1
        return year, month

    @staticmethod
    def _validate_static(year: int, month: int) -> None:
        if not (MIN_YEAR <= year <= MAX_YEAR):
            raise ValueError(f"Year must be between {MIN_YEAR} and {MAX_YEAR}")
        if not 1 <= month <= 12:
            raise ValueError("Month must be between 1 and 12")

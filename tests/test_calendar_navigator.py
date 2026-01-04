import unittest
from datetime import date

from calendar_app.core import CalendarNavigator


class TestCalendarNavigator(unittest.TestCase):
    def test_defaults_to_today(self) -> None:
        today = date.today()
        navigator = CalendarNavigator()
        month = navigator.current_month
        self.assertEqual((today.year, today.month), month.as_tuple())

    def test_set_month_validates_input(self) -> None:
        navigator = CalendarNavigator(year=2024, month=1)
        with self.assertRaises(ValueError):
            navigator.set_month(0, 1)
        with self.assertRaises(ValueError):
            navigator.set_month(2024, 13)

    def test_move_month_forward_and_backward(self) -> None:
        navigator = CalendarNavigator(year=2024, month=1)
        navigator.move_month(1)
        self.assertEqual((2024, 2), navigator.current_month.as_tuple())
        navigator.move_month(-2)
        self.assertEqual((2023, 12), navigator.current_month.as_tuple())

    def test_move_year_preserves_month(self) -> None:
        navigator = CalendarNavigator(year=2024, month=5)
        navigator.move_year(2)
        self.assertEqual((2026, 5), navigator.current_month.as_tuple())
        navigator.move_year(-5)
        self.assertEqual((2021, 5), navigator.current_month.as_tuple())

    def test_iter_weeks_covers_entire_month(self) -> None:
        navigator = CalendarNavigator(year=2024, month=2)
        weeks = list(navigator.iter_weeks())
        # February 2024 starts on a Thursday and has 29 days.
        self.assertEqual(5, len(weeks))
        flattened = [day for week in weeks for day in week if day != 0]
        self.assertEqual(set(range(1, 30)), set(flattened))


if __name__ == "__main__":
    unittest.main()

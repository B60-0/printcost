import unittest

from printcost.timeparse import TimeParseError, parse_time_to_hours


class TimeParseTests(unittest.TestCase):
    def test_decimal_hours(self):
        self.assertAlmostEqual(parse_time_to_hours("5.5"), 5.5)

    def test_hours_and_minutes(self):
        self.assertAlmostEqual(parse_time_to_hours("5h30m"), 5.5)
        self.assertAlmostEqual(parse_time_to_hours("5h 30m"), 5.5)

    def test_minutes_only(self):
        self.assertAlmostEqual(parse_time_to_hours("330m"), 5.5)

    def test_colon_time(self):
        self.assertAlmostEqual(parse_time_to_hours("5:30"), 5.5)
        self.assertAlmostEqual(parse_time_to_hours("1:30:00"), 1.5)

    def test_invalid_time(self):
        with self.assertRaises(TimeParseError):
            parse_time_to_hours("five hours")
        with self.assertRaises(TimeParseError):
            parse_time_to_hours("0")
        with self.assertRaises(TimeParseError):
            parse_time_to_hours("1:75")


if __name__ == "__main__":
    unittest.main()

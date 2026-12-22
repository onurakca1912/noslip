import unittest

from tally import parse_duration, total


class Tally(unittest.TestCase):
    def test_hours_and_minutes(self):
        self.assertEqual(parse_duration("1h 30m"), 90)
        self.assertEqual(parse_duration("2h"), 120)
        self.assertEqual(parse_duration("45m"), 45)

    def test_refuses_anything_else(self):
        for text in ("", "soon", "1h 30"):
            with self.assertRaises(ValueError):
                parse_duration(text)

    def test_decimal_hours(self):
        self.assertEqual(parse_duration("1.5h"), 90)
        self.assertEqual(parse_duration("0.25h"), 15)
        self.assertEqual(total(["1.5h: review"]), 90)

    def test_decimal_hours_are_not_cut(self):
        for text, minutes in (("2.05h", 123), ("4.10h", 246), ("8.20h", 492), ("8.45h", 507)):
            self.assertEqual(parse_duration(text), minutes)

    def test_total(self):
        self.assertEqual(total(["2h: draft", "", "45m: mail"]), 165)


if __name__ == "__main__":
    unittest.main()

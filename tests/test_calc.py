import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.calc import add, is_even, to_percent  # noqa: E402


class CalcTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative(self):
        self.assertEqual(add(-4, 1), -3)

    def test_is_even(self):
        self.assertTrue(is_even(10))
        self.assertFalse(is_even(7))

    def test_to_percent(self):
        self.assertEqual(to_percent(1, 4), 25)
        self.assertEqual(to_percent(3, 4), 75)
        self.assertEqual(to_percent(5, 5), 100)
        self.assertEqual(to_percent(0, 5), 0)
        self.assertEqual(to_percent(1, 0), 0)


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.calc import add, clamp, is_even, is_positive, subtract, to_percent  # noqa: E402


class CalcTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative(self):
        self.assertEqual(add(-4, 1), -3)

    def test_is_even(self):
        self.assertTrue(is_even(10))
        self.assertFalse(is_even(7))

    def test_clamp_within_bounds(self):
        self.assertEqual(clamp(5, 0, 10), 5)

    def test_clamp_below_lower_bound(self):
        self.assertEqual(clamp(-3, 0, 10), 0)

    def test_clamp_above_upper_bound(self):
        self.assertEqual(clamp(42, 0, 10), 10)

    def test_clamp_with_reversed_bounds(self):
        self.assertEqual(clamp(7, 10, 0), 10)

    def test_clamp_with_equal_bounds(self):
        self.assertEqual(clamp(0, 0, 0), 0)

    def test_subtract(self):
        self.assertEqual(subtract(7, 3), 4)
        self.assertEqual(subtract(3, 7), -4)
        self.assertEqual(subtract(0, 0), 0)

    def test_is_positive(self):
        self.assertIs(is_positive(5), True)
        self.assertIs(is_positive(0), False)
        self.assertIs(is_positive(-2), False)

    def test_to_percent(self):
        self.assertEqual(to_percent(1, 4), 25)
        self.assertEqual(to_percent(3, 4), 75)
        self.assertEqual(to_percent(5, 5), 100)
        self.assertEqual(to_percent(0, 5), 0)
        self.assertEqual(to_percent(1, 0), 0)


if __name__ == "__main__":
    unittest.main()

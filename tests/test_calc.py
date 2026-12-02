import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.calc import add, is_even, power  # noqa: E402


class CalcTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative(self):
        self.assertEqual(add(-4, 1), -3)

    def test_is_even(self):
        self.assertTrue(is_even(10))
        self.assertFalse(is_even(7))

    def test_power(self):
        self.assertEqual(power(2, 10), 1024)
        self.assertEqual(power(3, 2), 9)

    def test_power_exponent_zero(self):
        self.assertEqual(power(5, 0), 1)
        self.assertEqual(power(-7, 0), 1)

    def test_power_negative_exponent(self):
        self.assertEqual(power(2, -1), 0.5)
        self.assertEqual(power(2, -3), 0.125)


if __name__ == "__main__":
    unittest.main()

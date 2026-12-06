import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.calc import add, is_even, is_positive, subtract  # noqa: E402


class CalcTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative(self):
        self.assertEqual(add(-4, 1), -3)

    def test_is_even(self):
        self.assertTrue(is_even(10))
        self.assertFalse(is_even(7))

    def test_subtract_positive_result(self):
        self.assertEqual(subtract(7, 3), 4)

    def test_subtract_negative_result(self):
        self.assertEqual(subtract(3, 7), -4)

    def test_subtract_zero(self):
        self.assertEqual(subtract(0, 0), 0)

    def test_is_positive_true(self):
        self.assertTrue(is_positive(5))

    def test_is_positive_zero(self):
        self.assertFalse(is_positive(0))

    def test_is_positive_negative(self):
        self.assertFalse(is_positive(-2))


if __name__ == "__main__":
    unittest.main()

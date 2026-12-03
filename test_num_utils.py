"""num_utils 的单元测试。"""

import unittest

from num_utils import (
    digit_sum,
    from_base,
    in_range,
    is_power_of_two,
    to_base,
)


class ToBaseTest(unittest.TestCase):
    def test_binary(self):
        self.assertEqual(to_base(10, 2), "1010")

    def test_hex(self):
        self.assertEqual(to_base(255, 16), "ff")

    def test_zero(self):
        self.assertEqual(to_base(0, 8), "0")

    def test_negative(self):
        self.assertEqual(to_base(-8, 2), "-1000")

    def test_invalid_base(self):
        with self.assertRaises(ValueError):
            to_base(10, 1)


class FromBaseTest(unittest.TestCase):
    def test_binary(self):
        self.assertEqual(from_base("1010", 2), 10)

    def test_hex_upper(self):
        self.assertEqual(from_base("FF", 16), 255)

    def test_negative(self):
        self.assertEqual(from_base("-1000", 2), -8)

    def test_invalid_digit(self):
        with self.assertRaises(ValueError):
            from_base("102", 2)

    def test_roundtrip(self):
        for value in (0, 1, 42, 1024, -999):
            self.assertEqual(from_base(to_base(value, 7), 7), value)


class MiscTest(unittest.TestCase):
    def test_digit_sum(self):
        self.assertEqual(digit_sum(12345), 15)
        self.assertEqual(digit_sum(-12345), 15)

    def test_is_power_of_two(self):
        self.assertTrue(is_power_of_two(1))
        self.assertTrue(is_power_of_two(64))
        self.assertFalse(is_power_of_two(0))
        self.assertFalse(is_power_of_two(63))

    def test_in_range(self):
        self.assertTrue(in_range(5, 0, 10))
        self.assertTrue(in_range(0, 0, 10))
        self.assertFalse(in_range(11, 0, 10))


if __name__ == "__main__":
    unittest.main()

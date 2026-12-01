"""calculator.py 和 converter.py 的单元测试。

运行: python -m unittest -v
"""

import unittest

import calculator
import converter


class CalculatorTests(unittest.TestCase):
    def test_basic_operations(self):
        self.assertEqual(calculator.calculate("1 + 2 * 3"), 7)
        self.assertEqual(calculator.calculate("(1 + 2) ** 3"), 27)
        self.assertEqual(calculator.calculate("7 // 2"), 3)
        self.assertEqual(calculator.calculate("-2 ** 2"), -4)
        self.assertAlmostEqual(calculator.calculate("2 ** 0.5"), 2**0.5)

    def test_rejects_names_and_calls(self):
        for expr in ("__import__('os')", "True + 1", "x + 1"):
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    calculator.calculate(expr)

    def test_zero_division(self):
        with self.assertRaises(ValueError):
            calculator.calculate("1 / 0")

    def test_non_real_result(self):
        with self.assertRaises(ValueError):
            calculator.calculate("(-1) ** 0.5")

    def test_huge_exponent(self):
        with self.assertRaises(ValueError):
            calculator.calculate("9 ** 9999999")

    def test_trivial_powers(self):
        self.assertEqual(calculator.calculate("1 ** 20000"), 1)
        self.assertEqual(calculator.calculate("0 ** 20000"), 0)

    def test_nested_huge_power(self):
        with self.assertRaises(ValueError):
            calculator.calculate("(2 ** 10000) ** 10000")

    def test_float_exponent_overflow(self):
        with self.assertRaises(ValueError):
            calculator.calculate("9 ** 9999999.0")

    def test_large_but_allowed_result(self):
        self.assertEqual(calculator.calculate("2 ** 100000"), 2**100000)
        self.assertEqual(calculator.calculate("999 ** 10000"), 999**10000)

    def test_invalid_expression(self):
        with self.assertRaises(ValueError):
            calculator.calculate("1 +")


class ConverterTests(unittest.TestCase):
    def test_length(self):
        self.assertAlmostEqual(converter.convert(10, "km", "m"), 10000)
        self.assertAlmostEqual(converter.convert(1, "mi", "km"), 1.609344)

    def test_weight(self):
        self.assertAlmostEqual(converter.convert(2.5, "lb", "kg"), 1.133980925)

    def test_temperature(self):
        self.assertAlmostEqual(converter.convert(100, "c", "f"), 212)
        self.assertAlmostEqual(converter.convert(32, "f", "c"), 0)
        self.assertAlmostEqual(converter.convert(0, "k", "c"), -273.15)

    def test_below_absolute_zero(self):
        with self.assertRaises(ValueError):
            converter.convert(-274, "c", "k")

    def test_unknown_unit(self):
        with self.assertRaises(ValueError):
            converter.convert(1, "m", "kg")

    def test_non_finite_value(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    converter.convert(value, "m", "cm")

    def test_overflowing_conversion(self):
        with self.assertRaises(ValueError):
            converter.convert(1e308, "mi", "mm")


if __name__ == "__main__":
    unittest.main()

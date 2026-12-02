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

    def test_constants(self):
        self.assertAlmostEqual(calculator.calculate("pi"), 3.141592653589793)
        self.assertAlmostEqual(calculator.calculate("e"), 2.718281828459045)
        self.assertAlmostEqual(calculator.calculate("tau"), 2 * 3.141592653589793)
        self.assertAlmostEqual(calculator.calculate("pi * 2 ** 2"), 12.566370614359172)

    def test_functions(self):
        self.assertAlmostEqual(calculator.calculate("sqrt(16)"), 4)
        self.assertEqual(calculator.calculate("abs(-5)"), 5)
        self.assertEqual(calculator.calculate("max(1, 9, 3)"), 9)
        self.assertEqual(calculator.calculate("min(1, 9, 3)"), 1)
        self.assertEqual(calculator.calculate("pow(2, 10)"), 1024)
        self.assertAlmostEqual(calculator.calculate("round(3.14159, 2)"), 3.14)
        self.assertAlmostEqual(calculator.calculate("log10(1000)"), 3)
        self.assertAlmostEqual(calculator.calculate("degrees(pi)"), 180)
        self.assertAlmostEqual(calculator.calculate("sin(0) ** 2 + cos(0) ** 2"), 1)
        self.assertEqual(calculator.calculate("sqrt(abs(-9))"), 3)

    def test_base_literals_and_bitwise(self):
        self.assertEqual(calculator.calculate("0xff + 0b1010"), 265)
        self.assertEqual(calculator.calculate("0o17 & 0b1011"), 11)
        self.assertEqual(calculator.calculate("1 << 8 | 3"), 259)
        self.assertEqual(calculator.calculate("~5"), -6)
        self.assertEqual(calculator.calculate("255 ^ 15"), 240)

    def test_rejects_unknown_names_and_calls(self):
        for expr in ("nan", "inf", "__import__('os')", "math.sqrt(4)", "sqrt(x=4)"):
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    calculator.calculate(expr)

    def test_rejects_oversized_bitwise(self):
        with self.assertRaises(ValueError):
            calculator.calculate("1 << 9999999")
        with self.assertRaises(ValueError):
            calculator.calculate("pow(9, 9999999)")
        with self.assertRaises(ValueError):
            calculator.calculate("1.5 << 2")

    def test_function_domain_error(self):
        with self.assertRaises(ValueError):
            calculator.calculate("sqrt(-1)")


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

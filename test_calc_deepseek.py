# -*- coding: utf-8 -*-
"""calc_deepseek.py 的单元测试。

运行: python -m unittest -v test_calc_deepseek
或:   python -m unittest -v
"""

import unittest

import calc_deepseek


class CalcDeepSeekTests(unittest.TestCase):
    def test_basic_operations(self):
        self.assertEqual(calc_deepseek.calculate("3 + 4"), 7)
        self.assertEqual(calc_deepseek.calculate("3 + 4 * 2"), 11)
        self.assertEqual(calc_deepseek.calculate("(3 + 4) * 2"), 14)
        self.assertEqual(calc_deepseek.calculate("10 - 2 - 3"), 5)

    def test_division_and_modulo(self):
        self.assertEqual(calc_deepseek.calculate("10 / 2"), 5.0)
        self.assertEqual(calc_deepseek.calculate("10 // 3"), 3)
        self.assertEqual(calc_deepseek.calculate("10 % 3"), 1)

    def test_exponentiation(self):
        self.assertEqual(calc_deepseek.calculate("2 ** 10"), 1024)
        self.assertEqual(calc_deepseek.calculate("2 ^ 10"), 1024)
        self.assertEqual(calc_deepseek.calculate("2 ** 3 ** 2"), 512)  # right-assoc
        self.assertEqual(calc_deepseek.calculate("-2 ** 2"), -4)
        self.assertEqual(calc_deepseek.calculate("(-2) ** 2"), 4)

    def test_unary(self):
        self.assertEqual(calc_deepseek.calculate("-(3 + 4)"), -7)
        self.assertEqual(calc_deepseek.calculate("+5"), 5)
        self.assertEqual(calc_deepseek.calculate("3 * -2"), -6)

    def test_floats_and_exponent_notation(self):
        self.assertAlmostEqual(calc_deepseek.calculate("1.5 + 2.25"), 3.75)
        self.assertAlmostEqual(calc_deepseek.calculate(".5 * 4"), 2.0)
        self.assertAlmostEqual(calc_deepseek.calculate("1.5e3 / 3"), 500.0)
        self.assertAlmostEqual(calc_deepseek.calculate("2.5E-2 * 4"), 0.1)

    def test_zero_division(self):
        for expr in ("1 / 0", "1 // 0", "1 % 0"):
            with self.assertRaises(calc_deepseek.CalcError):
                calc_deepseek.calculate(expr)

    def test_invalid_input(self):
        for expr in ("3 +", "(1 + 2", "1 2", "abc", "1 $ 2", "2 ** ", "1e", "1e+"):
            with self.assertRaises(calc_deepseek.CalcError):
                calc_deepseek.calculate(expr)

    def test_complex_result_rejected(self):
        with self.assertRaises(calc_deepseek.CalcError):
            calc_deepseek.calculate("(-1) ** 0.5")

    def test_overflow_rejected(self):
        with self.assertRaises(calc_deepseek.CalcError):
            calc_deepseek.calculate("10 ** 400")

    def test_format_result(self):
        self.assertEqual(calc_deepseek.format_result(7), "7")
        self.assertEqual(calc_deepseek.format_result(5.0), "5")
        self.assertEqual(calc_deepseek.format_result(1.5), "1.5")


if __name__ == "__main__":
    unittest.main()
"""password_generator.py 的单元测试。

运行: python -m unittest -v
"""

import math
import unittest

import password_generator as pg


class CharsetTests(unittest.TestCase):
    def test_default_charset_contains_all_classes(self):
        charset = pg.build_charset()
        for ch in ("a", "A", "0", "!"):
            self.assertIn(ch, charset)

    def test_disabled_classes_are_excluded(self):
        charset = pg.build_charset(lower=False, upper=False, symbols=False)
        self.assertEqual(set(charset), set(pg.DIGITS))

    def test_exclude_ambiguous(self):
        charset = pg.build_charset(exclude_ambiguous=True)
        self.assertFalse(set(charset) & pg.AMBIGUOUS)

    def test_empty_charset_when_everything_disabled(self):
        self.assertEqual(pg.build_charset(lower=False, upper=False, digits=False, symbols=False), "")


class EntropyTests(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(pg.estimate_entropy(8, 10), 8 * math.log2(10))

    def test_zero_inputs(self):
        self.assertEqual(pg.estimate_entropy(0, 10), 0.0)
        self.assertEqual(pg.estimate_entropy(10, 0), 0.0)


class GeneratePasswordTests(unittest.TestCase):
    def test_length_and_charset(self):
        password = pg.generate_password(20)
        self.assertEqual(len(password), 20)
        self.assertTrue(all(ch in pg.build_charset() for ch in password))

    def test_each_selected_class_appears(self):
        password = pg.generate_password(8)
        self.assertTrue(any(ch.islower() for ch in password))
        self.assertTrue(any(ch.isupper() for ch in password))
        self.assertTrue(any(ch.isdigit() for ch in password))
        self.assertTrue(any(ch in pg.SYMBOLS for ch in password))

    def test_digits_only(self):
        password = pg.generate_password(
            12, lower=False, upper=False, symbols=False
        )
        self.assertEqual(len(password), 12)
        self.assertTrue(password.isdigit())

    def test_exclude_ambiguous_result(self):
        password = pg.generate_password(64, exclude_ambiguous=True)
        self.assertFalse(set(password) & pg.AMBIGUOUS)

    def test_too_short_for_selected_classes(self):
        with self.assertRaises(ValueError):
            pg.generate_password(2)

    def test_no_class_enabled(self):
        with self.assertRaises(ValueError):
            pg.generate_password(12, lower=False, upper=False, digits=False, symbols=False)

    def test_invalid_length(self):
        with self.assertRaises(ValueError):
            pg.generate_password(0)
        with self.assertRaises(ValueError):
            pg.generate_password(pg.MAX_LENGTH + 1)
        with self.assertRaises(TypeError):
            pg.generate_password("16")

    def test_passwords_are_not_identical(self):
        passwords = {pg.generate_password(24) for _ in range(20)}
        self.assertEqual(len(passwords), 20)


class CliTests(unittest.TestCase):
    def test_main_prints_requested_count(self):
        import contextlib
        import io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = pg.main(["-l", "12", "-n", "3", "--no-symbols"])
        lines = buf.getvalue().splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(len(line) == 12 for line in lines))

    def test_main_rejects_bad_count(self):
        with self.assertRaises(SystemExit):
            pg.main(["-n", "0"])

    def test_main_rejects_empty_charset(self):
        with self.assertRaises(SystemExit):
            pg.main(["--no-lower", "--no-upper", "--no-digits", "--no-symbols"])


if __name__ == "__main__":
    unittest.main()

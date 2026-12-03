"""text_utils.py 的单元测试。

运行: python -m unittest -v
"""

import unittest

from text_utils import slugify, to_snake_case, truncate


class SlugifyTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello World!"), "hello-world")
        self.assertEqual(slugify("  Python 3.12 新特性  "), "python-3-12")

    def test_accented_text(self):
        self.assertEqual(slugify("Café au lait"), "cafe-au-lait")

    def test_custom_separator(self):
        self.assertEqual(slugify("Hello World", separator="_"), "hello_world")

    def test_falls_back_to_none(self):
        self.assertEqual(slugify("中文"), "none")
        self.assertEqual(slugify("!!!"), "none")


class TruncateTests(unittest.TestCase):
    def test_short_text_unchanged(self):
        self.assertEqual(truncate("hello", 10), "hello")

    def test_exact_length_unchanged(self):
        self.assertEqual(truncate("hello", 5), "hello")

    def test_truncated_with_suffix(self):
        self.assertEqual(truncate("abcdefghij", 5), "ab...")
        self.assertEqual(truncate("abcdefghij", 5, suffix="~"), "abcd~")

    def test_tiny_length_does_not_break(self):
        self.assertEqual(truncate("abcdefghij", 2), "...")


class SnakeCaseTests(unittest.TestCase):
    def test_camel_case(self):
        self.assertEqual(to_snake_case("camelCase"), "camel_case")

    def test_spaces_and_dashes(self):
        self.assertEqual(to_snake_case("Hello World-test"), "hello_world_test")

    def test_already_snake_case(self):
        self.assertEqual(to_snake_case("already_snake"), "already_snake")

    def test_empty_text(self):
        self.assertEqual(to_snake_case(""), "")


if __name__ == "__main__":
    unittest.main()

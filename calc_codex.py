#!/usr/bin/env python3
"""Command-line calculator supporting +, -, *, /, %, **, and parentheses."""

import sys


class CalculationError(ValueError):
    """Raised when the calculator receives invalid input."""


def tokenize(expression):
    tokens = []
    index = 0

    while index < len(expression):
        char = expression[index]

        if char.isspace():
            index += 1
            continue

        if char == "*" and expression.startswith("**", index):
            tokens.append(("**", "**"))
            index += 2
            continue

        if char in "+-*/%()":
            tokens.append((char, char))
            index += 1
            continue

        if char.isdigit() or char == ".":
            start = index
            has_decimal_point = False

            while index < len(expression):
                current = expression[index]
                if current.isdigit():
                    index += 1
                elif current == ".":
                    if has_decimal_point:
                        raise CalculationError("Invalid number in expression.")
                    has_decimal_point = True
                    index += 1
                else:
                    break

            number_text = expression[start:index]
            if number_text == ".":
                raise CalculationError("Invalid number in expression.")

            try:
                if has_decimal_point:
                    number = float(number_text)
                else:
                    number = int(number_text)
            except ValueError as exc:
                raise CalculationError("Invalid number in expression.") from exc

            tokens.append(("NUMBER", number))
            continue

        raise CalculationError(f"Invalid character: {char!r}")

    tokens.append(("EOF", None))
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    @property
    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current
        self.position += 1
        return token

    def match(self, kind):
        if self.current[0] == kind:
            return self.advance()
        return None

    def expect(self, kind):
        token = self.match(kind)
        if token is None:
            raise CalculationError(f"Expected {kind!r} in expression.")
        return token

    def parse(self):
        result = self.parse_expression()
        self.expect("EOF")
        return result

    def parse_expression(self):
        value = self.parse_term()

        while self.current[0] in ("+", "-"):
            operator = self.advance()[0]
            right = self.parse_term()
            if operator == "+":
                value += right
            else:
                value -= right

        return value

    def parse_term(self):
        value = self.parse_factor()

        while self.current[0] in ("*", "/", "%"):
            operator = self.advance()[0]
            right = self.parse_factor()

            if operator == "*":
                value *= right
            elif operator == "/":
                if right == 0:
                    raise CalculationError("Division by zero.")
                value /= right
            else:
                if right == 0:
                    raise CalculationError("Modulo by zero.")
                value %= right

        return value

    def parse_factor(self):
        if self.match("+"):
            return self.parse_factor()
        if self.match("-"):
            return -self.parse_factor()

        return self.parse_power()

    def parse_power(self):
        value = self.parse_primary()

        if self.match("**"):
            value **= self.parse_factor()

        return value

    def parse_primary(self):
        if self.current[0] == "NUMBER":
            return self.advance()[1]

        if self.match("("):
            value = self.parse_expression()
            self.expect(")")
            return value

        raise CalculationError("Invalid or incomplete expression.")


def calculate(expression):
    if not expression.strip():
        raise CalculationError("No expression provided.")
    return Parser(tokenize(expression)).parse()


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else argv

    if not arguments:
        print("Usage: python3 calc_codex.py <expression>", file=sys.stderr)
        return 2

    expression = " ".join(arguments)

    try:
        result = calculate(expression)
    except CalculationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())

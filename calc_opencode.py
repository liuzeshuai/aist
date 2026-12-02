#!/usr/bin/env python3
"""Simple command-line calculator.

Usage:
    python3 calc_opencode.py 3 + 4          -> 7
    python3 calc_opencode.py 10 / 2         -> 5.0
    python3 calc_opencode.py 2 x 5          -> 10
    python3 calc_opencode.py 10 % 3         -> 1
    python3 calc_opencode.py 2 ** 5         -> 32
    python3 calc_opencode.py "10/2+3"       -> 8.0
"""

import re
import sys

NUMBER_RE = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)")
TOKEN_RE = re.compile(r"\s*([+-]?)(\d+(?:\.\d*)?|\.\d+)\s*(\*\*|[+\-*/xX%])?\s*")


class CalcError(Exception):
    """Raised for invalid input or invalid operations."""


def apply_operator(left, op, right):
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op in ("x", "*", "X"):
        return left * right
    if op == "/":
        if right == 0:
            raise CalcError("division by zero")
        return left / right
    if op == "%":
        if right == 0:
            raise CalcError("modulo by zero")
        return left % right
    if op == "**":
        if left == 0 and right < 0:
            raise CalcError("zero cannot be raised to a negative power")
        try:
            result = left ** right
        except OverflowError:
            raise CalcError("result too large")
        if isinstance(result, complex):
            raise CalcError("result is not a real number")
        return result
    raise CalcError("unsupported operator {!r} (use +, -, *, /, %, **, or x)".format(op))


def format_result(value, float_mode):
    """Format like the examples: 7, 5.0, 10, 8.0."""
    if not float_mode:
        if value == int(value):
            return str(int(value))
        return "{}".format(round(value, 10))
    rounded = round(value, 10)
    if rounded == int(rounded):
        return "{}.0".format(int(rounded))
    return "{}".format(rounded)


def evaluate_expression(expression):
    """Evaluate a chained expression, applying ** before * / % before + and -.

    Returns (value, float_mode). float_mode is True when the expression
    contains a decimal number or a division, so the output keeps .0.
    """
    expression = expression.strip()
    if not expression:
        raise CalcError("empty expression")

    tokens = []
    float_mode = False
    pos = 0
    expect_number = True

    while pos < len(expression):
        match = TOKEN_RE.match(expression, pos)
        if not match or match.end() == pos:
            raise CalcError("invalid character at position {}: {!r}".format(pos, expression[pos]))
        sign, number, op = match.groups()
        if "." in number:
            float_mode = True
        value = float(number)
        if sign == "-":
            value = -value
        if not expect_number:
            raise CalcError("expected an operator between numbers")
        tokens.append(value)
        expect_number = False
        if op is not None:
            tokens.append(op)
            if op == "/":
                float_mode = True
            expect_number = True
        pos = match.end()
        while pos < len(expression) and expression[pos].isspace():
            pos += 1

    if expect_number:
        raise CalcError("expression ends with an operator")

    # First pass: exponentiation (right-associative, highest precedence).
    powered = tokens[:]
    i = len(powered) - 2
    while i >= 1:
        if powered[i] == "**":
            powered[i - 1:i + 2] = [
                apply_operator(powered[i - 1], "**", powered[i + 1])
            ]
        i -= 2

    # Second pass: multiplication, division, and modulo.
    reduced = [powered[0]]
    i = 1
    while i < len(powered):
        op = powered[i]
        right = powered[i + 1]
        if op in ("x", "*", "X", "/", "%"):
            reduced[-1] = apply_operator(reduced[-1], op, right)
        else:
            reduced.append(op)
            reduced.append(right)
        i += 2

    # Third pass: addition and subtraction.
    result = reduced[0]
    i = 1
    while i < len(reduced):
        result = apply_operator(result, reduced[i], reduced[i + 1])
        i += 2

    return result, float_mode


def run_binary(left_str, op, right_str):
    if not NUMBER_RE.fullmatch(left_str) or not NUMBER_RE.fullmatch(right_str):
        raise CalcError("operands must be numbers")
    if op not in ("+", "-", "*", "x", "X", "/", "%", "**"):
        raise CalcError("unsupported operator {!r} (use +, -, *, /, %, **, or x)".format(op))

    left = float(left_str)
    right = float(right_str)
    float_mode = "." in left_str or "." in right_str or op == "/"
    return apply_operator(left, op, right), float_mode


def main(argv):
    try:
        if len(argv) == 4:
            value, float_mode = run_binary(argv[1], argv[2], argv[3])
        elif len(argv) == 2:
            value, float_mode = evaluate_expression(argv[1])
        else:
            print("Usage:")
            print("  python3 calc_opencode.py <number> <operator> <number>")
            print("  python3 calc_opencode.py <expression>")
            print("Examples:")
            print("  python3 calc_opencode.py 3 + 4")
            print("  python3 calc_opencode.py 10 / 2")
            print("  python3 calc_opencode.py 2 x 5")
            print("  python3 calc_opencode.py 10 % 3")
            print("  python3 calc_opencode.py 2 ** 5")
            print('  python3 calc_opencode.py "10/2+3"')
            return 1
    except CalcError as exc:
        print("Error: {}".format(exc))
        return 1
    except ZeroDivisionError:
        print("Error: division by zero")
        return 1

    print(format_result(value, float_mode))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
#!/usr/bin/env python3
"""Simple command-line calculator supporting +, -, *, /, %, and power (** or ^)."""

import argparse
import sys
from decimal import Decimal, DecimalException, InvalidOperation


def calculate(a, op, b):
    """Apply op to a and b and return the Decimal result."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return a / b
    if op == "%":
        if b == 0:
            raise ZeroDivisionError("modulo by zero")
        return a % b
    if op in ("^", "**"):
        return a ** b
    raise ValueError(f"unsupported operator: {op}")


def format_result(value):
    """Show integers without a trailing decimal point, otherwise trim zeros."""
    if value == value.to_integral_value():
        return str(value.quantize(Decimal(1)))
    return format(value.normalize(), "f")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Command-line calculator supporting + - * / % and power (** or ^).",
        usage="python3 calc_claude.py NUMBER OPERATOR NUMBER",
    )
    parser.add_argument("left", help="first number")
    parser.add_argument("operator", help="one of: + - * / % ** ^")
    parser.add_argument("right", help="second number")
    args = parser.parse_args(argv)

    try:
        a = Decimal(args.left)
        b = Decimal(args.right)
    except InvalidOperation:
        print(f"error: invalid number ({args.left!r}, {args.right!r})", file=sys.stderr)
        return 2

    try:
        result = calculate(a, args.operator, b)
    except ZeroDivisionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except DecimalException as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    try:
        print(format_result(result))
    except DecimalException as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
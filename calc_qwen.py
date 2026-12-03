#!/usr/bin/env python3
"""Simple command-line calculator (recursive-descent parser).

Usage:
    python3 calc_qwen.py "3 + 4"            -> 7
    python3 calc_qwen.py "3 + 4 * 2"        -> 11
    python3 calc_qwen.py "(3 + 4) * 2"      -> 14
    python3 calc_qwen.py "10 / 2"           -> 5.0
    python3 calc_qwen.py "10 // 3"          -> 3
    python3 calc_qwen.py "10 % 3"           -> 1
    python3 calc_qwen.py "2 ** 10"          -> 1024
    python3 calc_qwen.py "-2 ** 2"          -> -4

Grammar (standard precedence, right-associative **):
    expr    := term (('+' | '-') term)*
    term    := unary (('*' | '/' | '//' | '%') unary)*
    unary   := ('+' | '-') unary | power
    power   := atom ('**' unary)?
    atom    := NUMBER | '(' expr ')'
"""

import sys


class CalcError(Exception):
    """Raised for invalid input or invalid operations."""


# --- Tokenizer -----------------------------------------------------------

def tokenize(expression):
    tokens = []
    pos = 0
    length = len(expression)
    while pos < length:
        char = expression[pos]
        if char.isspace():
            pos += 1
            continue
        if char.isdigit() or char == ".":
            start = pos
            seen_dot = False
            while pos < length and (expression[pos].isdigit() or expression[pos] == "."):
                if expression[pos] == ".":
                    if seen_dot:
                        raise CalcError("invalid number near position {}".format(start))
                    seen_dot = True
                pos += 1
            tokens.append(("NUM", float(expression[start:pos])))
            continue
        two = expression[pos:pos + 2]
        if two in ("**", "//"):
            tokens.append(("OP", two))
            pos += 2
            continue
        if char in "+-*/%()":
            kind = "LPAREN" if char == "(" else "RPAREN" if char == ")" else "OP"
            tokens.append((kind, char))
            pos += 1
            continue
        raise CalcError("invalid character {!r} at position {}".format(char, pos))
    tokens.append(("EOF", None))
    return tokens


# --- Parser --------------------------------------------------------------

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    def peek(self):
        return self.tokens[self.index]

    def advance(self):
        token = self.tokens[self.index]
        self.index += 1
        return token

    def expect(self, kind, value=None):
        token = self.peek()
        if token[0] != kind or (value is not None and token[1] != value):
            raise CalcError("unexpected token {!r}".format(token[1]))
        return self.advance()

    def parse(self):
        value = self.parse_expr()
        if self.peek()[0] != "EOF":
            raise CalcError("unexpected token {!r}".format(self.peek()[1]))
        return value

    def parse_expr(self):
        value = self.parse_term()
        while self.peek()[0] == "OP" and self.peek()[1] in ("+", "-"):
            op = self.advance()[1]
            right = self.parse_term()
            value = value + right if op == "+" else value - right
        return value

    def parse_term(self):
        value = self.parse_unary()
        while self.peek()[0] == "OP" and self.peek()[1] in ("*", "/", "//", "%"):
            op = self.advance()[1]
            right = self.parse_unary()
            value = self._apply_multiplicative(value, op, right)
        return value

    def parse_unary(self):
        if self.peek()[0] == "OP" and self.peek()[1] in ("+", "-"):
            op = self.advance()[1]
            operand = self.parse_unary()
            return -operand if op == "-" else operand
        return self.parse_power()

    def parse_power(self):
        base = self.parse_atom()
        if self.peek()[0] == "OP" and self.peek()[1] == "**":
            self.advance()
            exponent = self.parse_unary()  # right-associative, allows -2 ** 2
            return self._apply_power(base, exponent)
        return base

    def parse_atom(self):
        token = self.peek()
        if token[0] == "NUM":
            self.advance()
            return token[1]
        if token[0] == "LPAREN":
            self.advance()
            value = self.parse_expr()
            self.expect("RPAREN")
            return value
        raise CalcError("unexpected token {!r}".format(token[1]))

    @staticmethod
    def _apply_multiplicative(left, op, right):
        if op == "*":
            return left * right
        if op == "/":
            if right == 0:
                raise CalcError("division by zero")
            return left / right
        if op == "//":
            if right == 0:
                raise CalcError("integer division by zero")
            return left // right
        if op == "%":
            if right == 0:
                raise CalcError("modulo by zero")
            return left % right
        raise CalcError("unsupported operator {!r}".format(op))

    @staticmethod
    def _apply_power(base, exponent):
        if base == 0 and exponent < 0:
            raise CalcError("zero cannot be raised to a negative power")
        try:
            result = base ** exponent
        except OverflowError:
            raise CalcError("result too large")
        except ValueError:
            # Python 2 raises ValueError for e.g. (-1) ** 0.5 instead of
            # returning a complex number like Python 3 does.
            raise CalcError("result is not a real number")
        if isinstance(result, complex):
            raise CalcError("result is not a real number")
        return result


def calculate(expression):
    return Parser(tokenize(expression)).parse()


def format_result(value):
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return "{:.10g}".format(value)
    return str(value)


def main(argv):
    if len(argv) != 2:
        print("Usage: python3 calc_qwen.py <expression>")
        print("Examples:")
        print('  python3 calc_qwen.py "3 + 4 * 2"')
        print('  python3 calc_qwen.py "(3 + 4) * 2"')
        print('  python3 calc_qwen.py "2 ** 10"')
        return 1
    try:
        value = calculate(argv[1])
    except CalcError as exc:
        print("Error: {}".format(exc))
        return 1
    print(format_result(value))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

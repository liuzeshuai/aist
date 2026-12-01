"""简易计算器

支持四则运算、整除、取模、乘方和括号，例如：
    python calculator.py "1 + 2 * 3"
    python calculator.py "(1 + 2) ** 3"
"""

import ast
import operator
import sys

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval(node):
    """递归求值 AST，只允许数字、运算符和括号。"""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](safe_eval(node.left), safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](safe_eval(node.operand))
    raise ValueError("不支持的表达式")


def calculate(expression):
    """计算表达式字符串并返回结果。"""
    return safe_eval(ast.parse(expression, mode="eval").body)


def main():
    if len(sys.argv) < 2:
        print('用法: python calculator.py "1 + 2 * 3"')
        return 1
    result = calculate(" ".join(sys.argv[1:]))
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    print(result)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(f"错误: {exc}")
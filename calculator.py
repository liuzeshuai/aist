"""简易计算器

支持四则运算、整除、取模、乘方和括号，例如：
    python calculator.py "1 + 2 * 3"
    python calculator.py "(1 + 2) ** 3"
"""

import ast
import math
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

# 整数结果的规模上限（二进制位数），约合 6 万位十进制。
# 既能覆盖常见的大数运算，又能避免构造超大整数耗尽内存或 CPU。
MAX_RESULT_BITS = 200_000

_RESULT_TOO_LARGE = "结果过大（超出计算上限）"


def _check_result_size(value):
    if value.bit_length() > MAX_RESULT_BITS:
        raise ValueError(_RESULT_TOO_LARGE)


def _pow_result_bits(base, exponent):
    """估算 base ** exponent 的结果位数（exponent 为正整数时）。"""
    if abs(base) <= 1:
        return 1  # 0、1、-1 的幂结果规模恒定
    if exponent > MAX_RESULT_BITS:
        return MAX_RESULT_BITS + 1
    return int(exponent * math.log2(abs(base))) + 1


def safe_eval(node):
    """递归求值 AST，只允许数字、运算符和括号。"""
    if (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    ):
        if isinstance(node.value, int):
            _check_result_size(node.value)
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = safe_eval(node.left)
        right = safe_eval(node.right)
        # 先按位数估算，避免 9 ** 9999999 或嵌套幂长时间占用 CPU/内存
        if (
            isinstance(node.op, ast.Pow)
            and isinstance(left, int)
            and isinstance(right, int)
            and right > 0
            and _pow_result_bits(left, right) > MAX_RESULT_BITS
        ):
            raise ValueError(_RESULT_TOO_LARGE)
        result = OPERATORS[type(node.op)](left, right)
        if isinstance(result, int) and not isinstance(result, bool):
            _check_result_size(result)
        return result
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](safe_eval(node.operand))
    raise ValueError("不支持的表达式")


def calculate(expression):
    """计算表达式字符串并返回结果。"""
    try:
        result = safe_eval(ast.parse(expression, mode="eval").body)
    except ZeroDivisionError:
        raise ValueError("除数不能为零") from None
    except OverflowError:
        raise ValueError("结果超出可表示范围") from None
    except RecursionError:
        raise ValueError("表达式嵌套过深") from None
    except SyntaxError:
        raise ValueError("表达式无效") from None
    if isinstance(result, complex):
        raise ValueError("结果不是实数（负数不能开偶次方）")
    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("结果超出可表示范围")
    if isinstance(result, int) and not isinstance(result, bool):
        _check_result_size(result)
    return result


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
    # Windows 控制台/重定向时默认可能是 gbk，确保中文提示正常显示
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    # Python 3.11+（及部分 3.10 补丁版）默认限制整数转字符串为 4300 位，
    # 这里放宽到计算上限以上，保证 calculate() 允许的结果都能正常打印。
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(100_000)
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(f"错误: {exc}")
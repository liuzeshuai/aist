"""简易计算器

支持四则运算、整除、取模、乘方、括号、位运算、数学常量和常用数学函数。
表达式中只允许数字、白名单常量、白名单函数与运算符，不会执行任意代码。

示例：
    python calculator.py "1 + 2 * 3"          # 7
    python calculator.py "(1 + 2) ** 3"       # 27
    python calculator.py "sqrt(2) ** 2"       # 2.0000000000000004
    python calculator.py "pi * 2 ** 2"        # 12.566370614359172
    python calculator.py "0xff + 0b1010"      # 265（十六进制与二进制字面量）
    python calculator.py "1 << 8 | 3"         # 259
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
    ast.BitAnd: operator.and_,
    ast.BitOr: operator.or_,
    ast.BitXor: operator.xor,
    ast.LShift: operator.lshift,
    ast.RShift: operator.rshift,
    ast.Invert: operator.invert,
}

# 整数结果的规模上限（二进制位数），约合 6 万位十进制。
# 既能覆盖常见的大数运算，又能避免构造超大整数耗尽内存或 CPU。
MAX_RESULT_BITS = 200_000

_RESULT_TOO_LARGE = "结果过大（超出计算上限）"

# 数学常量白名单：不暴露 inf / nan，避免绕过有限性校验。
CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}

# 数学函数白名单：函数名必须是普通标识符，不支持 obj.method 形式。
FUNCTIONS = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "pow": pow,
    "sqrt": math.sqrt,
    "floor": math.floor,
    "ceil": math.ceil,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "degrees": math.degrees,
    "radians": math.radians,
}


def _check_result_size(value):
    if isinstance(value, int) and not isinstance(value, bool):
        if value.bit_length() > MAX_RESULT_BITS:
            raise ValueError(_RESULT_TOO_LARGE)


def _check_finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("结果超出可表示范围")


def _pow_result_bits(base, exponent):
    """估算 base ** exponent 的结果位数（exponent 为正整数时）。"""
    if abs(base) <= 1:
        return 1  # 0、1、-1 的幂结果规模恒定
    if exponent > MAX_RESULT_BITS:
        return MAX_RESULT_BITS + 1
    return int(exponent * math.log2(abs(base))) + 1


def _call_function(name, func, args):
    """调用白名单函数，并对结果做与运算一致的规模/有限性检查。"""
    # pow 与 ** 等价，需提前按位数估算，避免 pow(9, 9999999) 耗尽内存
    if name == "pow" and len(args) == 2:
        base, exponent = args
        if (
            isinstance(base, int)
            and isinstance(exponent, int)
            and exponent > 0
            and _pow_result_bits(base, exponent) > MAX_RESULT_BITS
        ):
            raise ValueError(_RESULT_TOO_LARGE)
    try:
        result = func(*args)
    except ValueError:
        raise ValueError(f"函数 {name} 的参数超出定义域") from None
    except OverflowError:
        raise ValueError("结果超出可表示范围") from None
    _check_result_size(result)
    _check_finite(result)
    return result


def safe_eval(node):
    """递归求值 AST，只允许数字、常量、白名单函数和运算符。"""
    if (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    ):
        _check_result_size(node.value)
        return node.value
    if isinstance(node, ast.Name) and node.id in CONSTANTS:
        return CONSTANTS[node.id]
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise ValueError("不支持的函数调用")
        if node.keywords:
            raise ValueError("不支持关键字参数")
        name = node.func.id
        args = [safe_eval(arg) for arg in node.args]
        return _call_function(name, FUNCTIONS[name], args)
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = safe_eval(node.left)
        right = safe_eval(node.right)
        # 位运算只接受整数
        if isinstance(
            node.op, (ast.BitAnd, ast.BitOr, ast.BitXor, ast.LShift, ast.RShift)
        ) and (not isinstance(left, int) or not isinstance(right, int)):
            raise ValueError("位运算要求整数操作数")
        if isinstance(node.op, ast.LShift) and right < 0:
            raise ValueError("位移次数不能为负数")
        # 先按位数估算，避免 9 ** 9999999 或 1 << 9999999 长时间占用 CPU/内存
        if (
            isinstance(node.op, ast.Pow)
            and isinstance(left, int)
            and isinstance(right, int)
            and right > 0
            and _pow_result_bits(left, right) > MAX_RESULT_BITS
        ):
            raise ValueError(_RESULT_TOO_LARGE)
        if isinstance(node.op, ast.LShift) and right > 0:
            if left.bit_length() + right > MAX_RESULT_BITS:
                raise ValueError(_RESULT_TOO_LARGE)
        result = OPERATORS[type(node.op)](left, right)
        _check_result_size(result)
        return result
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        operand = safe_eval(node.operand)
        if isinstance(node.op, ast.Invert) and not isinstance(operand, int):
            raise ValueError("按位取反要求整数操作数")
        result = OPERATORS[type(node.op)](operand)
        _check_result_size(result)
        return result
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
    except TypeError:
        raise ValueError("参数数量或类型不受支持") from None
    if isinstance(result, complex):
        raise ValueError("结果不是实数（负数不能开偶次方）")
    _check_finite(result)
    if isinstance(result, int) and not isinstance(result, bool):
        _check_result_size(result)
    return result


def main():
    if len(sys.argv) < 2:
        print('用法: python calculator.py "1 + 2 * 3"')
        print("支持 + - * / // % ** 与位运算，以及 pi/e/tau 常量和 sqrt/pow 等函数")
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

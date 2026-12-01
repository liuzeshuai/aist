"""简易命令行计算器

支持四则运算、整除、取模、乘方和括号，以及常用数学函数与常量。
乘方可以用 Python 的 **，也可以用 ^，例如 2^10。

用法：
    python calculator.py "1 + 2 * 3"        # 直接计算
    python calculator.py "sqrt(16) + pi"    # 使用函数和常量
    python calculator.py                    # 交互模式，输入 q / exit 退出
"""

import ast
import math
import operator
import sys
from typing import Callable, Dict, Union

Number = Union[int, float]

# 二元运算符 -> 实现
BINARY_OPERATORS: Dict[type, Callable[[Number, Number], Number]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

# 一元运算符 -> 实现
UNARY_OPERATORS: Dict[type, Callable[[Number], Number]] = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

# 支持的常量
CONSTANTS: Dict[str, Number] = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
    "ans": 0,  # 运算结果，每次计算后更新
}

# 支持的函数
FUNCTIONS: Dict[str, Callable[..., Number]] = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "floor": math.floor,
    "ceil": math.ceil,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "log": math.log10,  # 常用对数，log(1000) = 3
    "ln": math.log,  # 自然对数
    "log2": math.log2,
    "exp": math.exp,
    "factorial": math.factorial,
}

MAX_EXPONENT = 1_000_000  # 指数上限，防止计算卡死


class CalculatorError(ValueError):
    """计算器可预期的错误，例如语法错误、未知名称或零除。"""


def evaluate(expression: str) -> Number:
    """计算表达式字符串并返回数值结果。

    使用 AST 白名单求值，只允许数字、常量、运算符和函数，
    不会执行字符串里的任意代码。
    """
    expression = expression.strip()
    if not expression:
        raise CalculatorError("表达式为空")

    expression = expression.replace("^", "**")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise CalculatorError("表达式语法有误") from exc

    result = _eval_node(tree.body)

    if isinstance(result, complex):
        raise CalculatorError("结果超出实数范围")
    if isinstance(result, float) and (math.isnan(result) or math.isinf(result)):
        raise CalculatorError("结果超出实数范围")

    CONSTANTS["ans"] = result
    return result


def _eval_node(node: ast.AST) -> Number:
    """递归求值 AST 节点，只接受白名单内的结构。"""
    if isinstance(node, ast.Constant):
        value = node.value
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise CalculatorError(f"不支持的值: {value!r}")
        return value

    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        if node.id in FUNCTIONS:
            raise CalculatorError(f"函数 {node.id} 需要加括号调用")
        raise CalculatorError(f"未知的名称: {node.id}")

    if isinstance(node, ast.BinOp):
        op = BINARY_OPERATORS.get(type(node.op))
        if op is None:
            raise CalculatorError(f"不支持的运算符: {type(node.op).__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise CalculatorError("指数过大")
        try:
            return op(left, right)
        except ZeroDivisionError as exc:
            raise CalculatorError("除数不能为零") from exc
        except OverflowError as exc:
            raise CalculatorError("结果过大，无法计算") from exc

    if isinstance(node, ast.UnaryOp):
        op = UNARY_OPERATORS.get(type(node.op))
        if op is None:
            raise CalculatorError(f"不支持的一元运算符: {type(node.op).__name__}")
        return op(_eval_node(node.operand))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise CalculatorError("不支持的函数调用")
        if node.keywords:
            raise CalculatorError("函数不支持关键字参数")
        if len(node.args) > 2:
            raise CalculatorError("函数参数过多")
        args = [_eval_node(arg) for arg in node.args]
        try:
            return FUNCTIONS[node.func.id](*args)
        except (ValueError, TypeError) as exc:
            raise CalculatorError(f"函数 {node.func.id} 参数不合法") from exc
        except OverflowError as exc:
            raise CalculatorError("结果过大，无法计算") from exc

    raise CalculatorError("不支持的表达式")


def format_number(value: Number) -> str:
    """把结果格式化成简洁的字符串。"""
    if isinstance(value, int):
        return str(value)
    if value.is_integer() and abs(value) < 1e16:
        return str(int(value))
    return f"{value:.12g}"


def run(expression: str) -> str:
    """计算表达式并返回用于显示的字符串。"""
    return format_number(evaluate(expression))


def repl() -> None:
    """交互模式。"""
    print("简易计算器 —— 输入表达式直接计算，输入 q / exit 退出")
    print("示例: 1+2*3    sqrt(16)    2^10    0.1+0.2    ans")
    while True:
        try:
            line = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        if line.lower() in {"q", "quit", "exit"}:
            break
        try:
            print(run(line))
        except CalculatorError as exc:
            print(f"错误: {exc}")
        except Exception as exc:  # 交互模式下保证不崩溃
            print(f"未知错误: {exc}")


def main(argv=None) -> int:
    argv = sys.argv if argv is None else argv
    if len(argv) > 1:
        expression = " ".join(argv[1:])
        try:
            print(run(expression))
        except CalculatorError as exc:
            print(f"错误: {exc}", file=sys.stderr)
            return 1
        return 0

    repl()
    return 0


if __name__ == "__main__":
    sys.exit(main())
"""简易计算器

支持四则运算、幂、取模和括号，以及常用数学函数与常量。
支持 ^ 作为乘方，例如 2^10。

用法：
    python calculator.py "1 + 2 * 3"      # 直接计算
    python calculator.py "sqrt(16) + pi"  # 使用函数和常量
    python calculator.py                  # 交互模式，输入 q 退出
"""

import ast
import math
import operator
import sys

# 运算符 -> 实现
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

# 常量
CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
    "ans": 0,  # 上一次的结果，交互模式下会更新
}

# 函数 -> 实现
FUNCTIONS = {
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
    "log": math.log10,   # 常用对数，log(1000) = 3
    "ln": math.log,      # 自然对数
    "log2": math.log2,
    "exp": math.exp,
    "factorial": math.factorial,
}

MAX_POWER = 1_000_000  # 幂的指数上限，防止卡死


def safe_eval(node):
    """递归解析 AST，只允许白名单内的数字、常量、运算符和函数。"""
    if isinstance(node, ast.Expression):
        return safe_eval(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"不支持的值: {node.value!r}")

    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise ValueError(f"未知的名称: {node.id}")

    if isinstance(node, ast.BinOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError(f"不支持的运算符: {type(node.op).__name__}")
        left, right = safe_eval(node.left), safe_eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_POWER:
            raise ValueError("指数过大")
        result = op(left, right)
        if isinstance(result, complex):
            raise ValueError("结果超出实数范围")
        return result

    if isinstance(node, ast.UnaryOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError(f"不支持的一元运算符: {type(node.op).__name__}")
        return op(safe_eval(node.operand))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
            raise ValueError("不支持的函数调用")
        if node.keywords:
            raise ValueError("函数不支持关键字参数")
        if len(node.args) > 2:
            raise ValueError("参数过多")
        args = [safe_eval(arg) for arg in node.args]
        return FUNCTIONS[node.func.id](*args)

    raise ValueError(f"不支持的表达式")


def calculate(expression: str):
    """计算表达式字符串并返回结果。"""
    expression = expression.replace("^", "**")  # 允许 ^ 作为乘方
    tree = ast.parse(expression, mode="eval")
    result = safe_eval(tree)
    CONSTANTS["ans"] = result
    return result


def format_result(value):
    """整数直接输出；浮点数去掉浮点误差和多余的 0。"""
    if isinstance(value, int):
        return str(value)
    if value.is_integer() and abs(value) < 1e16:
        return str(int(value))
    return f"{value:.12g}"


def explain_error(exc: Exception) -> str:
    """把异常转换成友好的提示。"""
    if isinstance(exc, ZeroDivisionError):
        return "除数不能为零"
    if isinstance(exc, SyntaxError):
        return "表达式语法有误"
    if isinstance(exc, OverflowError):
        return "结果过大，无法计算"
    if isinstance(exc, (ValueError, TypeError)):
        return str(exc) or "计算错误"
    return f"未知错误: {exc}"


def run_expression(expression: str) -> str:
    """计算并返回显示用的字符串。"""
    return format_result(calculate(expression))


def repl():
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
            print(run_expression(line))
        except Exception as exc:  # 交互模式下保证不崩溃
            print(f"错误: {explain_error(exc)}")


def main():
    if len(sys.argv) > 1:
        expression = " ".join(sys.argv[1:])
        try:
            print(run_expression(expression))
        except Exception as exc:
            sys.exit(f"错误: {explain_error(exc)}")
    else:
        repl()


if __name__ == "__main__":
    main()
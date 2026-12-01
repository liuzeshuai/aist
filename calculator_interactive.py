"""交互式命令行计算器，复用 calculator.py 的安全表达式求值。"""

from calculator import calculate


def main() -> None:
    print("交互式计算器：输入算式计算，输入 q 退出。")
    while True:
        try:
            expression = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已退出计算器。")
            return
        if expression.lower() in {"q", "quit", "exit"}:
            print("已退出计算器。")
            return
        if not expression:
            continue
        try:
            result = calculate(expression)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            print(result)
        except (ValueError, TypeError) as error:
            print(f"错误：{error}")


if __name__ == "__main__":
    main()

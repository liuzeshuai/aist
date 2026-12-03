"""带历史记录和内存功能的计算器，复用 calculator.py 的安全表达式求值。

在普通算式的基础上，额外支持：

- ``ans``：引用上一次的计算结果
- ``history``：查看本次会话的计算历史
- ``undo``：撤销最近一次计算
- ``clear``：清空计算历史（不影响内存）
- ``mc`` / ``mr`` / ``ms`` / ``m+`` / ``m-``：清除、读取、存入、加上、减去内存值

示例：
    python calc_history.py
    > 1 + 2 * 3
    7
    > ans ** 2
    49
    > m+
    > mr
    49
    > history
    1: 1 + 2 * 3 = 7
    2: ans ** 2 = 49
"""

import re
import sys

from calculator import calculate

_ANS_PATTERN = re.compile(r"\bans\b")


def _normalize(result):
    """把整数值的浮点数转换成 int，与命令行计算器的输出保持一致。"""
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


class Calculator:
    """维护计算历史与内存值的计算器。"""

    def __init__(self):
        self._history = []
        self._memory = 0

    @property
    def history(self):
        """返回历史结果的副本。"""
        return list(self._history)

    @property
    def memory(self):
        """返回当前内存值。"""
        return self._memory

    @property
    def last_result(self):
        """返回最近一次的计算结果，没有历史时返回 0。"""
        return self._history[-1] if self._history else 0

    def evaluate(self, expression):
        """计算表达式，支持 ans 引用，并把结果写入历史。"""
        text = expression.strip()
        if not text:
            raise ValueError("表达式不能为空")
        # ans 使用 repr 插入，确保浮点数精度和负号都能正确参与运算。
        replaced = _ANS_PATTERN.sub(repr(self.last_result), text)
        result = _normalize(calculate(replaced))
        self._history.append(result)
        return result

    def undo(self):
        """撤销最近一次计算并返回被撤销的结果。"""
        if not self._history:
            raise IndexError("没有可撤销的计算记录")
        return self._history.pop()

    def clear_history(self):
        """清空计算历史。"""
        self._history.clear()

    def memory_store(self):
        """把最近一次的计算结果存入内存。"""
        self._memory = self.last_result
        return self._memory

    def memory_add(self):
        """把最近一次的计算结果加到内存。"""
        self._memory = _normalize(self._memory + self.last_result)
        return self._memory

    def memory_subtract(self):
        """从内存中减去最近一次的计算结果。"""
        self._memory = _normalize(self._memory - self.last_result)
        return self._memory

    def memory_clear(self):
        """清除内存值。"""
        self._memory = 0
        return self._memory


def _print_history(calculator):
    if not calculator.history:
        print("历史记录为空。")
        return
    for index, result in enumerate(calculator.history, start=1):
        print(f"{index}: {result}")


def main():
    calculator = Calculator()
    print("带历史/内存的计算器：输入算式计算，输入 help 查看命令，输入 q 退出。")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已退出计算器。")
            return
        if not line:
            continue
        command = line.lower()
        if command in {"q", "quit", "exit"}:
            print("已退出计算器。")
            return
        if command in {"help", "?", "h"}:
            print("命令：history 查看历史 | undo 撤销 | clear 清空历史")
            print("      mc 清除内存 | mr 读取内存 | ms 存入内存 | m+ 加到内存 | m- 从内存减去")
            print("      ans 表示上一次结果 | q 退出")
            continue
        if command == "history":
            _print_history(calculator)
            continue
        if command == "undo":
            try:
                print(f"已撤销，移除的结果为 {calculator.undo()}")
            except IndexError as error:
                print(f"错误：{error}")
            continue
        if command == "clear":
            calculator.clear_history()
            print("历史记录已清空。")
            continue
        if command == "mc":
            calculator.memory_clear()
            print("内存已清除。")
            continue
        if command in {"ms", "mr", "m+", "m-"}:
            if not calculator.history:
                print("错误：还没有计算结果，无法操作内存")
                continue
            if command == "ms":
                print(calculator.memory_store())
            elif command == "mr":
                print(calculator.memory)
            elif command == "m+":
                print(calculator.memory_add())
            else:
                print(calculator.memory_subtract())
            continue
        try:
            print(calculator.evaluate(line))
        except (ValueError, TypeError) as error:
            print(f"错误：{error}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    # 与 calculator.py 保持一致，避免打印大整数时触发默认的位数限制。
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(100_000)
    main()
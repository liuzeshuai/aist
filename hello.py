#!/usr/bin/env python3
"""示例脚本：斐波那契数列与简单统计。"""

from __future__ import annotations


def fib(n: int) -> list[int]:
    """返回前 n 个斐波那契数。"""
    seq = []
    a, b = 0, 1
    for _ in range(n):
        seq.append(a)
        a, b = b, a + b
    return seq


def main() -> None:
    nums = fib(10)
    print("前 10 个斐波那契数:", nums)
    print("总和:", sum(nums))
    print("平均值:", sum(nums) / len(nums))


if __name__ == "__main__":
    main()

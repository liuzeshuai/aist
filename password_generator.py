#!/usr/bin/env python3
"""命令行密码生成器。

使用 secrets 模块生成密码，可按需选择字符集、排除易混淆字符，并估算熵值。

用法:
    python3 password_generator.py
    python3 password_generator.py -l 24 -n 3
    python3 password_generator.py --no-symbols --exclude-ambiguous
    python3 password_generator.py -l 20 --entropy
"""

from __future__ import annotations

import argparse
import math
import secrets
import string

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"

# 容易在字体中混淆的字符，例如 0 和 O、1 和 l。
AMBIGUOUS = set("0O1lI|`'\"{}[]()/\\")

MAX_LENGTH = 4096


def build_charset(
    *,
    lower: bool = True,
    upper: bool = True,
    digits: bool = True,
    symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> str:
    """按选项拼出可用字符集，未选中的字符类别不会出现。"""
    pools = []
    if lower:
        pools.append(LOWER)
    if upper:
        pools.append(UPPER)
    if digits:
        pools.append(DIGITS)
    if symbols:
        pools.append(SYMBOLS)

    # dict.fromkeys 去重并保持顺序，防止不同类别里的重复字符被重复计算。
    charset = "".join(dict.fromkeys("".join(pools)))
    if exclude_ambiguous:
        charset = "".join(ch for ch in charset if ch not in AMBIGUOUS)
    return charset


def estimate_entropy(length: int, charset_size: int) -> float:
    """估算随机密码的信息熵（单位：bit）。"""
    if length <= 0 or charset_size <= 0:
        return 0.0
    return length * math.log2(charset_size)


def _shuffle(items: list[str]) -> None:
    """使用密码学安全的随机数做 Fisher-Yates 洗牌。"""
    for i in range(len(items) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        items[i], items[j] = items[j], items[i]


def generate_password(
    length: int = 16,
    *,
    lower: bool = True,
    upper: bool = True,
    digits: bool = True,
    symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> str:
    """生成一个至少包含各类别一个字符的随机密码。"""
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("length 必须是整数")
    if length < 1:
        raise ValueError("密码长度必须大于 0")
    if length > MAX_LENGTH:
        raise ValueError(f"密码长度不能超过 {MAX_LENGTH}")

    options = dict(
        lower=lower,
        upper=upper,
        digits=digits,
        symbols=symbols,
        exclude_ambiguous=exclude_ambiguous,
    )
    pools = []
    for enabled, pool in (
        (lower, LOWER),
        (upper, UPPER),
        (digits, DIGITS),
        (symbols, SYMBOLS),
    ):
        if enabled:
            filtered = [ch for ch in pool if not (exclude_ambiguous and ch in AMBIGUOUS)]
            if filtered:
                pools.append(filtered)

    if not pools:
        raise ValueError("至少要启用一种字符类别")
    if length < len(pools):
        raise ValueError(f"密码长度至少为 {len(pools)}，才能包含所有已选字符类别")

    charset = build_charset(**options)
    if not charset:
        raise ValueError("可用字符集为空")

    # 先保证每个已选类别至少出现一次，再用完整字符集补足并打乱顺序。
    chars = [secrets.choice(pool) for pool in pools]
    chars.extend(secrets.choice(charset) for _ in range(length - len(chars)))
    _shuffle(chars)
    return "".join(chars)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="命令行密码生成器")
    p.add_argument("-l", "--length", type=int, default=16, help="密码长度，默认 16")
    p.add_argument("-n", "--count", type=int, default=1, help="生成数量，默认 1")
    p.add_argument("--no-lower", action="store_true", help="不使用小写字母")
    p.add_argument("--no-upper", action="store_true", help="不使用大写字母")
    p.add_argument("--no-digits", action="store_true", help="不使用数字")
    p.add_argument("--no-symbols", action="store_true", help="不使用符号")
    p.add_argument("-x", "--exclude-ambiguous", action="store_true", help="排除易混淆字符")
    p.add_argument("--entropy", action="store_true", help="显示每个密码的估算熵值")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.count < 1:
        raise SystemExit("--count 必须大于 0")

    options = dict(
        lower=not args.no_lower,
        upper=not args.no_upper,
        digits=not args.no_digits,
        symbols=not args.no_symbols,
        exclude_ambiguous=args.exclude_ambiguous,
    )
    try:
        charset = build_charset(**options)
        if not charset:
            raise ValueError("至少要启用一种字符类别")
        for _ in range(args.count):
            password = generate_password(args.length, **options)
            if args.entropy:
                bits = estimate_entropy(len(password), len(charset))
                print(f"{password}  ({bits:.1f} bit)")
            else:
                print(password)
    except (TypeError, ValueError) as exc:
        raise SystemExit(f"错误: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

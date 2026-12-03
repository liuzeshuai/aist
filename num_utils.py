"""数值小工具：进制转换、整数拆解和范围判断。

用法示例：
    from num_utils import to_base, from_base, digit_sum, is_power_of_two

    to_base(255, 16)          # "ff"
    from_base("1010", 2)      # 10
    digit_sum(12345)          # 15
    is_power_of_two(64)       # True
"""

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def to_base(number: int, base: int = 2) -> str:
    """把十进制整数转换成指定进制（2-36）的字符串。

    负数会保留前导负号，0 返回 "0"。
    """
    if not 2 <= base <= 36:
        raise ValueError("base must be between 2 and 36")
    number = int(number)
    if number == 0:
        return "0"
    negative = number < 0
    number = abs(number)
    out = []
    while number:
        number, remainder = divmod(number, base)
        out.append(DIGITS[remainder])
    prefix = "-" if negative else ""
    return prefix + "".join(reversed(out))


def from_base(text: str, base: int = 2) -> int:
    """把指定进制（2-36）的字符串解析成十进制整数。"""
    if not 2 <= base <= 36:
        raise ValueError("base must be between 2 and 36")
    text = text.strip().lower()
    if not text:
        raise ValueError("empty string")
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    value = 0
    for char in text:
        try:
            digit = DIGITS.index(char)
        except ValueError:
            raise ValueError("invalid digit {!r} for base {}".format(char, base))
        if digit >= base:
            raise ValueError("invalid digit {!r} for base {}".format(char, base))
        value = value * base + digit
    return -value if negative else value


def digit_sum(number: int) -> int:
    """返回整数各位数字之和（忽略符号）。"""
    return sum(int(char) for char in str(abs(int(number))))


def is_power_of_two(number: int) -> bool:
    """判断正整数是否为 2 的幂。"""
    number = int(number)
    return number > 0 and (number & (number - 1)) == 0


def in_range(value: float, low: float, high: float) -> bool:
    """判断 value 是否落在闭区间 [low, high] 内。"""
    return low <= value <= high

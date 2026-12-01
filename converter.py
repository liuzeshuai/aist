"""简易单位换算器

支持长度、重量和温度的换算，例如：
    python converter.py 10 km m
    python converter.py 2.5 lb kg
    python converter.py 100 c f

用法: python converter.py <数值> <原单位> <目标单位>
     python converter.py --list        列出所有支持的单位
"""

import math
import sys

# 以“米”为基准的长度单位（1 单位 = N 米）
LENGTH = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
    "in": 0.0254,
    "ft": 0.3048,
    "mi": 1609.344,
}

# 以“千克”为基准的重量单位（1 单位 = N 千克）
WEIGHT = {
    "g": 0.001,
    "kg": 1.0,
    "t": 1000.0,
    "oz": 0.028349523125,
    "lb": 0.45359237,
}

# 温度需要特殊公式，单独处理
TEMPERATURE = ("c", "f", "k")


def convert_length(value, src, dst):
    return value * LENGTH[src] / LENGTH[dst]


def convert_weight(value, src, dst):
    return value * WEIGHT[src] / WEIGHT[dst]


def convert_temperature(value, src, dst):
    # 先换算成摄氏度，再换算成目标单位
    if src == "c":
        celsius = value
    elif src == "f":
        celsius = (value - 32) * 5 / 9
    else:
        celsius = value - 273.15

    if celsius < -273.15:
        raise ValueError("温度不能低于绝对零度（-273.15 °C）")

    if dst == "c":
        return celsius
    if dst == "f":
        return celsius * 9 / 5 + 32
    return celsius + 273.15


def convert(value, src, dst):
    """把 value 从 src 单位换算为 dst 单位。"""
    if not math.isfinite(value):
        raise ValueError("数值必须是有限数")
    src, dst = src.lower(), dst.lower()
    if src in LENGTH and dst in LENGTH:
        result = convert_length(value, src, dst)
    elif src in WEIGHT and dst in WEIGHT:
        result = convert_weight(value, src, dst)
    elif src in TEMPERATURE and dst in TEMPERATURE:
        result = convert_temperature(value, src, dst)
    else:
        raise ValueError(f"不支持的单位组合: {src} -> {dst}")
    if not math.isfinite(result):
        raise ValueError("换算结果超出可表示范围")
    return result


def format_number(value):
    """按 10 位有效数字输出，自动去掉多余的尾零。"""
    if value == 0:
        value = 0.0  # 把 -0.0 归一为 0
    return f"{value:.10g}"


def list_units():
    print("长度:", " ".join(LENGTH))
    print("重量:", " ".join(WEIGHT))
    print("温度:", " ".join(TEMPERATURE))


def main():
    args = sys.argv[1:]
    if args and args[0] in ("--list", "-l"):
        list_units()
        return 0
    if len(args) != 3:
        print("用法: python converter.py <数值> <原单位> <目标单位>")
        print("      python converter.py --list")
        return 1

    try:
        value = float(args[0])
    except ValueError:
        raise ValueError(f"无法解析数值: {args[0]}") from None
    result = convert(value, args[1], args[2])
    if not math.isfinite(result):
        raise ValueError("换算结果超出可表示范围")
    print(
        f"{format_number(value)} {args[1].lower()} = "
        f"{format_number(result)} {args[2].lower()}"
    )
    return 0


if __name__ == "__main__":
    # Windows 控制台/重定向时默认可能是 gbk，确保中文提示正常显示
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(f"错误: {exc}")

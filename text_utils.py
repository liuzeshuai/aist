"""文本处理小工具：提供 slug、截断和命名转换函数。

用法示例：
    from text_utils import slugify, truncate, to_snake_case
"""

import re
import unicodedata


def slugify(text: str, separator: str = "-") -> str:
    """把文本转成适合用作 URL 的短横线格式。"""
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    lowered = ascii_text.lower()
    slug = re.sub(r"[^a-z0-9]+", separator, lowered).strip(separator)
    return slug or "none"


def truncate(text: str, length: int = 20, suffix: str = "...") -> str:
    """按长度截断文本，超出部分用 suffix 代替。"""
    if len(text) <= length:
        return text
    return text[: max(0, length - len(suffix))] + suffix


def to_snake_case(text: str) -> str:
    """把驼峰或空格分隔的文本转成下划线格式。"""
    step1 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
    step2 = re.sub(r"\s+", "_", step1.strip())
    return re.sub(r"[^a-zA-Z0-9]+", "_", step2).strip("_").lower()

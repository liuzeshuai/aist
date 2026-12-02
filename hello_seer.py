"""SeerAI 环境自检脚本：输出当前时间、系统信息和当前目录文件列表。

用法：
    python hello_seer.py             # 完整输出
    python hello_seer.py --no-files  # 跳过文件列表
"""

import argparse
import datetime
import os
import platform


def print_header(title: str, width: int = 40) -> None:
    """打印带分隔线的标题。"""
    print("=" * width)
    print(title)
    print("=" * width)


def print_system_info() -> None:
    """打印时间和系统信息。"""
    now = datetime.datetime.now()
    print(f"Current Time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Operating System: {platform.system()} {platform.release()}")
    print(f"Python Version: {platform.python_version()}")


def print_file_list(directory: str) -> None:
    """按名称排序列出目录内容，目录名后加分隔符以便区分。"""
    print(f"\nFiles in {directory}:")
    try:
        entries = sorted(os.listdir(directory), key=str.lower)
    except OSError as exc:
        print(f"Error listing files: {exc}")
        return

    if not entries:
        print("- (empty)")
        return

    for name in entries:
        suffix = "/" if os.path.isdir(os.path.join(directory, name)) else ""
        print(f"- {name}{suffix}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="SeerAI 环境自检")
    parser.add_argument("--no-files", action="store_true", help="跳过文件列表")
    args = parser.parse_args(argv)

    print_header("Welcome to SeerAI 4.7.1 Environment")
    print_system_info()
    if not args.no_files:
        print_file_list(os.path.dirname(os.path.abspath(__file__)))
    print("=" * 40)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

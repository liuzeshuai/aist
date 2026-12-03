#!/usr/bin/env python3
"""一个简单的命令行待办事项工具。

数据保存在 ~/.todo.json，纯标准库实现。

用法:
    python3 todo.py add "买牛奶" --due 2026-12-05 --tag 生活
    python3 todo.py list
    python3 todo.py list --all
    python3 todo.py done 1
    python3 todo.py undone 1
    python3 todo.py rm 2
    python3 todo.py clear
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

STORE = Path.home() / ".todo.json"


# ---------- 数据层 ----------

def load_items() -> list[dict]:
    if not STORE.exists():
        return []
    try:
        data = json.loads(STORE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit(f"无法读取 {STORE}: {exc}")
    if not isinstance(data, list):
        sys.exit(f"{STORE} 格式不正确：期望 JSON 数组")
    return [it for it in data if isinstance(it, dict)]


def save_items(items: list[dict]) -> None:
    """先写临时文件再原子替换，避免写一半损坏数据。"""
    STORE.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=STORE.parent, prefix=".todo-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(items, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, STORE)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def next_id(items: list[dict]) -> int:
    return max((it.get("id", 0) for it in items), default=0) + 1


def find_index(items: list[dict], item_id: int) -> int:
    for i, it in enumerate(items):
        if it.get("id") == item_id:
            return i
    sys.exit(f"找不到编号为 {item_id} 的待办")


def parse_due(text: str) -> str:
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        sys.exit(f"--due 需要 YYYY-MM-DD 格式，收到: {text!r}")


# ---------- 命令 ----------

def cmd_add(args) -> None:
    title = args.title.strip()
    if not title:
        sys.exit("标题不能为空")
    items = load_items()
    item = {
        "id": next_id(items),
        "title": title,
        "done": False,
        "due": parse_due(args.due) if args.due else None,
        "tag": args.tag or None,
        "created": datetime.now().isoformat(timespec="seconds"),
    }
    items.append(item)
    save_items(items)
    print(f"已添加 #{item['id']}: {title}")


def cmd_list(args) -> None:
    items = load_items()
    shown = items if args.all else [it for it in items if not it.get("done")]

    if not shown:
        print("暂无待办" + ("" if args.all else "（用 --all 查看已完成的）"))
        return

    today = date.today()
    width = max(len(it.get("title", "")) for it in shown)
    for it in shown:
        mark = "x" if it.get("done") else " "
        extras = []
        if it.get("tag"):
            extras.append(f"@{it['tag']}")
        if it.get("due"):
            due = date.fromisoformat(it["due"])
            delta = (due - today).days
            if delta < 0 and not it.get("done"):
                extras.append(f"逾期 {due.isoformat()} ({-delta} 天)")
            elif delta == 0:
                extras.append("今天到期")
            else:
                extras.append(f"截止 {due.isoformat()} ({delta} 天)")
        suffix = "  " + "  ".join(extras) if extras else ""
        print(f"[{mark}] #{it['id']:<3} {it.get('title', ''):<{width}}{suffix}")


def _toggle(done: bool):
    def handler(args) -> None:
        items = load_items()
        it = items[find_index(items, args.id)]
        it["done"] = done
        save_items(items)
        print(f"#{args.id} 已标记为{'完成' if done else '未完成'}")
    return handler


def cmd_rm(args) -> None:
    items = load_items()
    removed = items.pop(find_index(items, args.id))
    save_items(items)
    print(f"已删除 #{args.id}: {removed.get('title', '')}")


def cmd_clear(args) -> None:
    items = load_items()
    if args.done_only:
        remaining = [it for it in items if not it.get("done")]
        n = len(items) - len(remaining)
        save_items(remaining)
        print(f"已清除 {n} 条已完成待办")
        return
    if not items:
        print("列表本来就是空的")
        return
    if not args.yes:
        sys.exit("这会删除全部待办，请加 --yes 确认")
    save_items([])
    print(f"已清空 {len(items)} 条待办")


# ---------- 入口 ----------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="命令行待办事项工具")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("add", help="添加待办")
    a.add_argument("title", help="待办内容")
    a.add_argument("--due", help="截止日期 YYYY-MM-DD")
    a.add_argument("--tag", help="标签，例如 工作/生活")
    a.set_defaults(func=cmd_add)

    l = sub.add_parser("list", help="列出待办")
    l.add_argument("-a", "--all", action="store_true", help="包含已完成项")
    l.set_defaults(func=cmd_list)

    for name, done, desc in (("done", True, "标记完成"), ("undone", False, "标记未完成")):
        s = sub.add_parser(name, help=desc)
        s.add_argument("id", type=int)
        s.set_defaults(func=_toggle(done))

    r = sub.add_parser("rm", help="删除待办")
    r.add_argument("id", type=int)
    r.set_defaults(func=cmd_rm)

    c = sub.add_parser("clear", help="清空待办")
    c.add_argument("--done-only", action="store_true", help="只清空已完成的")
    c.add_argument("--yes", action="store_true", help="确认清空全部")
    c.set_defaults(func=cmd_clear)

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
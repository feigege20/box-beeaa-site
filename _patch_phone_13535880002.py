# -*- coding: utf-8 -*-
"""
box.beeaa.com 全站号码统一: 13535880002 -> 13535880002
作用域: 本 worktree 内的所有文本文件 (排除 .git / node_modules / 二进制)
规则顺序: 先复合格式, 再裸号码, 避免二次替换产生错串
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
EXTS = (".html", ".htm", ".txt", ".xml", ".json", ".js", ".mjs", ".css", ".md", ".webmanifest", ".py")
SKIP_DIRS = {".git", "node_modules", ".cache", "images", "_b_tier_archive_2026-08-27"}

# 复合格式优先; 目标号码使用 13535880002 (裸) / 135-3588-0002 (带横线) / +86 13535880002 (显示)
RULES = [
    # WhatsApp 链接: wa.me/8613535880002 -> wa.me/8613535880002
    ("wa.me/8613535880002", "wa.me/8613535880002"),
    # WhatsApp 显示文本: +86 13535880002 或 +86 13535880002 统一为 +86 13535880002
    ("+86 13535880002", "+86 13535880002"),
    ("+86 13535880002", "+86 13535880002"),
    ("+86-13535880002", "+86-13535880002"),
    # 带横线显示
    ("135-3588-0002", "135-3588-0002"),
    ("135 3588 0002", "135 3588 0002"),
    # 裸号码最后
    ("13535880002", "13535880002"),
]


def main():
    dry = "--dry" in sys.argv
    scanned = 0
    changed = 0
    counts = [0] * len(RULES)
    residual = []

    for root, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            if not name.lower().endswith(EXTS):
                continue
            path = os.path.join(root, name)
            scanned += 1
            try:
                with open(path, "r", encoding="utf-8", newline="") as f:
                    s = f.read()
            except (UnicodeDecodeError, OSError):
                continue

            orig = s
            for i, (a, b) in enumerate(RULES):
                if a in s:
                    counts[i] += s.count(a)
                    s = s.replace(a, b)
            if s != orig:
                changed += 1
                if not dry:
                    with open(path, "w", encoding="utf-8", newline="") as f:
                        f.write(s)
            if "13535880002" in s or "135-3588-0002" in s:
                residual.append(os.path.relpath(path, ROOT))

    print("=" * 64)
    print("mode     :", "DRY-RUN" if dry else "PATCH")
    print("root     :", ROOT)
    print("scanned  :", scanned)
    print("changed  :", changed)
    for i, (a, b) in enumerate(RULES):
        print("  r%d %-28s -> %-26s : %d" % (i + 1, a, b, counts[i]))
    print("residual :", len(residual), "files still containing old number")
    for p in residual[:10]:
        print("   !", p)
    print("=" * 64)


if __name__ == "__main__":
    main()

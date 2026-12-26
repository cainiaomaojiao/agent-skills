#!/usr/bin/env python3
"""Create a style-library folder from the bundled template and example card.

Usage:
    python scripts/init_library.py ./style-library
    python scripts/init_library.py ./style-library --force   # overwrite template + cards.json
"""
import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
ASSETS = SKILL_ROOT / "assets"


def main():
    ap = argparse.ArgumentParser(description="初始化风格图鉴目录")
    ap.add_argument("dest", help="要创建/更新的风格库目录，例如 ./style-library")
    ap.add_argument("--force", action="store_true", help="覆盖已有的 template.html 和 cards.json（不会删除 media）")
    args = ap.parse_args()

    dest = Path(args.dest).expanduser().resolve()
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("template.html", "cards.json"):
        if (dest / name).exists() and not args.force:
            sys.exit(f"{name} 已存在于 {dest}；确认要覆盖请加 --force（media 不会被删除）")

    shutil.copyfile(ASSETS / "template.html", dest / "template.html")
    (dest / "cards.json").write_text((ASSETS / "cards.example.json").read_text(encoding="utf-8"), encoding="utf-8")
    media = dest / "media"
    media.mkdir(exist_ok=True)
    shutil.copyfile(ASSETS / "example-poster.svg", media / "example-poster.svg")
    print(f"OK -> {dest}（template.html + cards.json + 示例素材）")


if __name__ == "__main__":
    main()

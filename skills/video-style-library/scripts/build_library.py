#!/usr/bin/env python3
"""Validate cards.json and build an offline index.html style atlas.

Usage:
    python scripts/build_library.py ./style-library
"""
import argparse
import json
import os
import sys
from pathlib import Path

PLACEHOLDER = '/*__CARDS_JSON__*/{"cards":[]}'
MOTION_LABELS = {"景别", "运镜", "转场", "卡点", "节奏", "镜头时长", "时长", "机位"}
MOTION_TERMS = ("景别", "运镜", "转场", "卡点", "推近", "拉远", "横移", "一镜到底")


def prompt_text(card):
    p = card.get("prompt")
    if isinstance(p, str):
        return p.strip()
    if isinstance(p, dict):
        return str(p.get("zh") or p.get("en") or "").strip()
    return ""


def main():
    ap = argparse.ArgumentParser(description="校验 cards.json 并生成离线风格图鉴 index.html")
    ap.add_argument("library", nargs="?", default=".", help="含 cards.json 与 template.html 的风格库目录")
    args = ap.parse_args()
    lib = Path(args.library).expanduser().resolve()

    cards_path = lib / "cards.json"
    template_path = lib / "template.html"
    if not cards_path.is_file():
        sys.exit(f"找不到 {cards_path}")
    if not template_path.is_file():
        sys.exit(f"找不到 {template_path}")
    try:
        data = json.loads(cards_path.read_text(encoding="utf-8"))
    except Exception as exc:
        sys.exit(f"cards.json 不是合法 JSON: {exc}")
    cards = data.get("cards")
    if not isinstance(cards, list) or not cards:
        sys.exit("cards.json 里没有卡片")

    problems = []
    warnings = []
    seen = set()
    for idx, c in enumerate(cards, 1):
        if not isinstance(c, dict):
            problems.append(f"第 {idx} 张卡不是对象")
            continue
        cid = str(c.get("id") or "")
        tag = cid or f"#{idx}"
        if not cid:
            problems.append(f"{tag}: 缺少 id")
        elif cid in seen:
            problems.append(f"{tag}: id 重复")
        seen.add(cid)
        for key in ("title", "category", "summary", "preview", "prompt"):
            if not c.get(key):
                problems.append(f"{tag}: 缺少 {key}")
        p = c.get("preview") or {}
        if not isinstance(p, dict):
            problems.append(f"{tag}: preview 必须是对象")
            p = {}
        for k in ("src", "poster"):
            rel = p.get(k)
            if not rel:
                continue
            rel_s = str(rel).replace("\\", "/")
            if os.path.isabs(rel_s) or ".." in rel_s.split("/"):
                problems.append(f"{tag}: preview.{k} 必须是库内相对路径: {rel}")
            elif not (lib / rel_s).is_file():
                problems.append(f"{tag}: preview.{k} 文件不存在: {rel_s}")
        text = prompt_text(c)
        if not text:
            problems.append(f"{tag}: prompt.zh / prompt 为空")
        for s in (c.get("specs") or []):
            if isinstance(s, dict) and str(s.get("label", "")).strip() in MOTION_LABELS:
                warnings.append(f"{tag}: specs 里的「{s.get('label')}」属于动效库，不属于画风卡")
        for term in MOTION_TERMS:
            if term in text:
                warnings.append(f"{tag}: prompt 里出现「{term}」，画风提示词应只写画风/质感")
        for t in (c.get("tags") or []):
            if str(t).strip() in MOTION_LABELS:
                warnings.append(f"{tag}: tag「{t}」属于动效库")

    if problems:
        print("卡片校验失败:", file=sys.stderr)
        for x in problems:
            print("  - " + x, file=sys.stderr)
        sys.exit(1)

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if "</script" in payload.lower():
        sys.exit("卡片内容里包含 </script>，会破坏页面")
    tpl = template_path.read_text(encoding="utf-8")
    if PLACEHOLDER not in tpl:
        sys.exit("template.html 缺少数据占位符 /*__CARDS_JSON__*/")
    html = tpl.replace(PLACEHOLDER, payload, 1)
    out = lib / "index.html"
    out.write_text(html, encoding="utf-8", newline="\n")

    for w in warnings:
        print("WARN " + w)
    cats = sorted({str(c.get("category", "")) for c in cards if isinstance(c, dict)})
    print(f"OK -> {out} | cards={len(cards)} | categories={','.join(cats)} | bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()

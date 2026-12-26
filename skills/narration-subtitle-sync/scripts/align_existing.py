# -*- coding: utf-8 -*-
"""已有「一句一个 wav」→ 量时长 → timing.json（不用管你用什么 TTS 做的）。

用法:
  python align_existing.py out/demo                    # 目录里 01.wav 02.wav ...
  python align_existing.py out/demo --script script.txt
  python align_existing.py out/demo --out out/demo/timing.json --gap 0.35
"""
import argparse
import array
import io
import json
import os
import re
import sys
import wave


def numbered_wavs(folder):
    items = []
    for f in os.listdir(folder):
        m = re.match(r"^(\d+)\.wav$", f, re.I)
        if m:
            items.append((int(m.group(1)), os.path.join(folder, f)))
    items.sort()
    return [p for _, p in items]


def dur_of(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--script", default="", help="一行一句的稿子（不给就用文件名当文字）")
    ap.add_argument("--out", default="", help="默认 <folder>/timing.json")
    ap.add_argument("--gap", type=float, default=0.35)
    args = ap.parse_args()

    files = numbered_wavs(args.folder)
    if not files:
        sys.exit("没找到 01.wav 这种编号的 wav：%s" % args.folder)
    texts = []
    if args.script:
        for raw in io.open(args.script, encoding="utf-8"):
            s = raw.strip()
            if s and not s.startswith("#"):
                texts.append(s)
        if len(texts) < len(files):
            sys.exit("稿子行数(%d) 比 wav 数量(%d) 少" % (len(texts), len(files)))
    out = args.out or os.path.join(args.folder, "timing.json")
    timing, cursor = [], 0.0
    for i, p in enumerate(files, 1):
        d = dur_of(p)
        text = texts[i - 1] if texts else os.path.basename(p)
        timing.append(dict(i=i, text=text, start=round(cursor, 3),
                           end=round(cursor + d, 3), dur=round(d, 3)))
        cursor += d + args.gap
    io.open(out, "w", encoding="utf-8").write(json.dumps(timing, ensure_ascii=False, indent=1))
    print("wrote %s  (%d lines, %.1fs)" % (out, len(timing), timing[-1]["end"]))


if __name__ == "__main__":
    main()

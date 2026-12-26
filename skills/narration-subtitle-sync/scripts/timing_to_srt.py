# -*- coding: utf-8 -*-
"""timing.json → 字幕文件（.srt 或 .ass）

用法:
  python timing_to_srt.py out/demo/timing.json out/demo/subtitles.srt
  python timing_to_srt.py timing.json out.ass --format ass
  python timing_to_srt.py timing.json out.srt --shift -0.05      # 整条提前 50ms
"""
import argparse
import io
import json
import sys


def load(path):
    data = json.load(io.open(path, encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("lines") or data.get("timing") or []
    return data


def ts_srt(t):
    if t < 0:
        t = 0
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def ts_ass(t):
    if t < 0:
        t = 0
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return "%d:%02d:%02d.%02d" % (h, m, s, cs)


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},64,&H00FFFFFF,&H000000FF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,60,60,180,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timing")
    ap.add_argument("out")
    ap.add_argument("--format", choices=["srt", "ass"], default="")
    ap.add_argument("--shift", type=float, default=0.0, help="整条平移（秒），正=推后，负=提前")
    ap.add_argument("--font", default="Microsoft YaHei")
    args = ap.parse_args()

    rows = load(args.timing)
    if not rows:
        sys.exit("timing 里没内容：" + args.timing)
    fmt = args.format or ("ass" if args.out.lower().endswith(".ass") else "srt")

    if fmt == "srt":
        buf = []
        for n, r in enumerate(rows, 1):
            s = float(r["start"]) + args.shift
            e = float(r["end"]) + args.shift
            buf.append("%d\n%s --> %s\n%s\n" % (n, ts_srt(s), ts_srt(e), str(r.get("text", "")).strip()))
        io.open(args.out, "w", encoding="utf-8-sig").write("\n".join(buf))
    else:
        buf = [ASS_HEAD.replace("{font}", args.font)]
        for n, r in enumerate(rows, 1):
            s = float(r["start"]) + args.shift
            e = float(r["end"]) + args.shift
            txt = str(r.get("text", "")).strip().replace("\n", "\\N")
            buf.append("Dialogue: 0,%s,%s,Default,,0,0,0,,%s\n" % (ts_ass(s), ts_ass(e), txt))
        io.open(args.out, "w", encoding="utf-8-sig").write("".join(buf))
    print("wrote %s (%s, %d lines)" % (args.out, fmt, len(rows)))


if __name__ == "__main__":
    main()

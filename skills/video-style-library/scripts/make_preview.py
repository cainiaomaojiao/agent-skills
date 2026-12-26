#!/usr/bin/env python3
"""Cut a short looping GIF preview + JPG poster from a reference video with ffmpeg.

Usage:
    python scripts/make_preview.py --video ref.mp4 --start 8 --duration 4 \
        --id ink-ride --library ./style-library
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def run(cmd):
    got = subprocess.run(cmd, capture_output=True)
    if got.returncode != 0:
        msg = got.stderr.decode("utf-8", errors="replace").strip()[-500:]
        sys.exit(f"ffmpeg failed: {msg or got.returncode}")


def main():
    ap = argparse.ArgumentParser(description="从视频剪 3–5 秒 GIF 预览 + 封面图")
    ap.add_argument("--video", required=True, help="参考视频路径")
    ap.add_argument("--start", type=float, required=True, help="起始秒，例如 8")
    ap.add_argument("--duration", type=float, default=4.0, help="时长秒；建议 3–5（默认 4）")
    ap.add_argument("--id", required=True, help="卡片 id，小写字母/数字/连字符，例如 ink-ride")
    ap.add_argument("--library", default=".", help="风格库目录；输出到 <library>/media/")
    ap.add_argument("--width", type=int, default=640, help="GIF 宽（默认 640）")
    ap.add_argument("--fps", type=int, default=10, help="GIF 帧率（默认 10）")
    ap.add_argument("--colors", type=int, default=128, help="调色板颜色数（默认 128）")
    ap.add_argument("--poster-at", type=float, default=None, help="封面截图秒；默认 起点+55%%时长")
    args = ap.parse_args()

    if not ID_RE.match(args.id):
        sys.exit("--id 只能用小写字母、数字和连字符，不能有首尾连字符或连续连字符")
    if not (1.0 <= args.duration <= 8.0):
        sys.exit("--duration 建议 3–5 秒，允许范围 1–8")
    video = Path(args.video).expanduser().resolve()
    if not video.is_file():
        sys.exit(f"视频不存在: {video}")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("找不到 ffmpeg，请先安装并确保在 PATH 中")

    lib = Path(args.library).expanduser().resolve()
    media = lib / "media"
    media.mkdir(parents=True, exist_ok=True)
    gif = media / f"{args.id}.gif"
    poster = media / f"{args.id}-poster.jpg"

    vf = (
        f"fps={args.fps},scale={args.width}:-2:flags=lanczos,"
        "split[a][b];[a]palettegen=max_colors=%d:stats_mode=diff[p];"
        "[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" % args.colors
    )
    run([ffmpeg, "-y", "-v", "error", "-ss", str(args.start), "-t", str(args.duration),
         "-i", str(video), "-vf", vf, "-loop", "0", str(gif)])

    poster_at = args.poster_at if args.poster_at is not None else args.start + args.duration * 0.55
    run([ffmpeg, "-y", "-v", "error", "-ss", str(poster_at), "-i", str(video),
         "-frames:v", "1", "-vf", f"scale={int(args.width * 1.5)}:-2:flags=lanczos", str(poster)])

    size = gif.stat().st_size
    print(f"OK -> {gif} ({size / 1024:.0f} KB)")
    print(f"OK -> {poster}")
    if size > 4 * 1024 * 1024:
        print("提示：GIF 超过 4 MB，可降低 --width / --fps / --colors，或缩短 --duration")


if __name__ == "__main__":
    main()

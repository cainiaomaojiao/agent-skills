# -*- coding: utf-8 -*-
"""ffmpeg 把字幕烧进视频（硬字幕）。

用法:
  python burn_subs.py 成片.mp4 字幕.srt 成片_字幕.mp4
  python burn_subs.py 成片.mp4 字幕.ass 成片_字幕.mp4 --font "Microsoft YaHei"

说明:
  - Windows 下 ffmpeg 的 subtitles 滤镜怕「路径里的盘符冒号/中文」，所以先把字幕拷到临时目录、
    在临时目录里用相对文件名调 ffmpeg，绕开转义问题。
  - 视频/输出用绝对路径就行。
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("subs")
    ap.add_argument("out")
    ap.add_argument("--font", default="Microsoft YaHei")
    ap.add_argument("--size", default="18", help="libass 字号（默认 18，约等于屏高 1/16）")
    ap.add_argument("--crf", default="18")
    args = ap.parse_args()

    video, subs, out = (os.path.abspath(x) for x in (args.video, args.subs, args.out))
    if not os.path.isfile(video):
        sys.exit("找不到视频：" + video)
    if not os.path.isfile(subs):
        sys.exit("找不到字幕：" + subs)

    tmp = tempfile.mkdtemp(prefix="burnsub_")
    try:
        local = os.path.join(tmp, "subs" + os.path.splitext(subs)[1])
        shutil.copyfile(subs, local)
        name = os.path.basename(local)
        style = ("FontName=%s,FontSize=%s,PrimaryColour=&H00FFFFFF,"
                 "OutlineColour=&H10101010,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=90"
                 % (args.font, args.size))
        vf = "subtitles=%s:force_style='%s'" % (name, style)
        cmd = ["ffmpeg", "-y", "-i", video, "-vf", vf,
               "-c:v", "libx264", "-crf", args.crf, "-pix_fmt", "yuv420p",
               "-c:a", "copy", out]
        print(" ".join(cmd))
        subprocess.run(cmd, check=True, cwd=tmp)
        print("wrote", out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""真人整段录音 → faster-whisper 转写（带时间戳）→ timing.json

用法（用装了 faster-whisper 的 python）:
  python whisper_timing.py 录音.m4a --out out/timing.json --model small --lang zh

注意（踩过的坑，见 references/pitfalls.md）:
  - 不要直接把音频路径交给 faster-whisper 解码（av 版本不兼容会炸）：
    本脚本先用 ffmpeg 转 16k 单声道 wav，再用标准库 wave 读成 numpy 数组喂进去。
  - 国内下模型要 HF_ENDPOINT=https://hf-mirror.com（下面已默认设置）。
  - 结果是「按句/分段」的时间戳，文字可能同音错字 → 打开 timing.json 自己改 text（时间别动）。
"""
import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
import wave


def to_wav16k(src):
    tmp = os.path.join(tempfile.gettempdir(), "whisper_timing_16k.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                    "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", tmp], check=True)
    return tmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default="zh")
    ap.add_argument("--device", default="cpu", help="cpu / cuda")
    args = ap.parse_args()

    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    import numpy as np
    from faster_whisper import WhisperModel

    wav = to_wav16k(args.audio)
    with wave.open(wav, "rb") as w:
        sr = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    model = WhisperModel(args.model, device=args.device, compute_type="int8")
    segs, info = model.transcribe(data, language=args.lang, beam_size=5, vad_filter=True)

    timing = []
    for i, s in enumerate(segs, 1):
        timing.append(dict(i=i, text=s.text.strip(),
                           start=round(float(s.start), 3), end=round(float(s.end), 3),
                           dur=round(float(s.end - s.start), 3)))
    io.open(args.out, "w", encoding="utf-8").write(json.dumps(timing, ensure_ascii=False, indent=1))
    print("wrote %s  (%d lines, %.1fs)  lang=%s" % (args.out, len(timing), timing[-1]["end"], info.language))
    print("→ 接下来人工校对 text（同音错字），时间别动。");


if __name__ == "__main__":
    main()

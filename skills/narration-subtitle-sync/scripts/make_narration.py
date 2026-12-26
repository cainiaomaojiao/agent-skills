# -*- coding: utf-8 -*-
"""把「一行一句」的稿子 → 逐句旁白 wav + full.wav + timing.json

为什么时间一定对得上：一句一个文件，时长是量出来的（不是估的）。

用法：
  # 克隆配音（用装了 qwen-tts 的那个 python 跑）
  <venv>/bin/python make_narration.py script.txt --out out/demo \
      --engine qwen3tts --device cpu \
      --model ~/Qwen3-TTS/models/Qwen3-TTS-12Hz-0.6B-Base \
      --ref-audio ref_short.wav \
      --ref-text-file ref_short.txt
  （Windows 的 venv 是 <venv>/Scripts/python.exe）

  # 普通 TTS（edge-tts，系统 python 就能跑）
  python make_narration.py script.txt --out out/demo --engine edge --voice zh-CN-YunxiNeural

  # 只重做某一句：删掉 out/demo/07.wav 再跑（已存在的跳过；--force 全部重做）
"""
import argparse
import asyncio
import io
import json
import os
import subprocess
import sys
import time
import wave

GAP_DEFAULT = 0.35


# ---------------------------------------------------------------- 基础工具
def read_script(path):
    lines = []
    with io.open(path, encoding="utf-8") as f:
        for raw in f:
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            lines.append(s)
    return lines


def write_wav_i16(path, samples, sr):
    """samples: list[int] (int16) 或 numpy int16 数组。"""
    import array
    if hasattr(samples, "tolist"):
        samples = samples.tolist()
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(array.array("h", samples).tobytes())


def wav_info(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        return n / float(sr), sr, w.getnchannels(), w.getsampwidth(), None


def wav_read_i16(path):
    with wave.open(path, "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, "只支持 16-bit 单声道 wav"
        sr = w.getframerate()
        import array
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
        return a, sr


def build_full(outdir, files, sr_ref, gap):
    """把逐句 wav 拼成 full.wav（重读已有文件，保证跟磁盘一致）。"""
    import array
    parts, cur = [], 0.0
    for p in files:
        a, sr = wav_read_i16(p)
        if sr != sr_ref:
            raise SystemExit("采样率不一致：%s sr=%s != %s" % (p, sr, sr_ref))
        parts.append(a)
        cur += len(a) / float(sr)
        parts.append(array.array("h", [0]) * int(sr * gap))
    full = array.array("h")
    for p in parts:
        full.extend(p)
    full = full[:-int(sr_ref * gap)] if gap > 0 and len(full) > int(sr_ref * gap) else full
    path = os.path.join(outdir, "full.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr_ref)
        w.writeframes(full.tobytes())
    return path, len(full) / float(sr_ref)


def write_timing(outdir, lines, files, durations, gap):
    timing, cursor = [], 0.0
    for i, (text, dur) in enumerate(zip(lines, durations), 1):
        timing.append(dict(i=i, text=text, start=round(cursor, 3),
                           end=round(cursor + dur, 3), dur=round(dur, 3)))
        cursor += dur + gap
    p = os.path.join(outdir, "timing.json")
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=1)
    return p, timing


# ---------------------------------------------------------------- 引擎
def synth_qwen(lines, files, args, outdir):
    """用 Qwen3-TTS 克隆参考声音逐句合成。返回 (durations, sr, note)"""
    import numpy as np
    import torch
    from qwen_tts import Qwen3TTSModel

    ref_text = args.ref_text
    if args.ref_text_file:
        ref_text = io.open(args.ref_text_file, encoding="utf-8").read().strip()
    if not ref_text:
        raise SystemExit("克隆需要 --ref-text 或 --ref-text-file（要和参考录音逐字对应）")

    dtype = torch.float32 if args.device.startswith("cpu") else torch.bfloat16
    t0 = time.time()
    print("loading model ...", flush=True)
    model = Qwen3TTSModel.from_pretrained(args.model, device_map=args.device, dtype=dtype)
    print("loaded in %.1fs" % (time.time() - t0), flush=True)

    durs, sr = [], None
    for i, text in enumerate(lines, 1):
        p = files[i - 1]
        if os.path.exists(p) and not args.force:
            d, sr, *_ = wav_info(p)
            durs.append(d)
            print("[%d/%d] skip %s (%.1fs)" % (i, len(lines), os.path.basename(p), d), flush=True)
            continue
        t1 = time.time()
        wavs, sr = model.generate_voice_clone(
            text=text, language=args.lang, ref_audio=args.ref_audio, ref_text=ref_text
        )
        w = np.asarray(wavs[0], dtype=np.float32)
        # 防爆音 + 转 int16
        w = np.clip(w, -1.0, 1.0)
        w_i16 = (w * 32767.0).astype(np.int16)
        tmp = p + ".tmp.wav"
        write_wav_i16(tmp, w_i16, sr)
        os.replace(tmp, p)
        d = len(w) / float(sr)
        durs.append(d)
        print("[%d/%d] %.1fs audio in %.1fs — %s" % (i, len(lines), d, time.time() - t1, text[:20]),
              flush=True)
        if args.device.startswith("cuda"):
            print("    VRAM peak %.2f GB" % (torch.cuda.max_memory_allocated() / 1024 ** 3),
                  flush=True)
    return durs, sr


def synth_edge(lines, files, args, outdir):
    """edge-tts（微软在线语音，不用克隆，做测试/占位用）。"""
    import edge_tts

    async def one(text, mp3):
        await edge_tts.Communicate(text, args.voice).save(mp3)

    durs, sr = [], None
    for i, text in enumerate(lines, 1):
        p = files[i - 1]
        if os.path.exists(p) and not args.force:
            d, sr, *_ = wav_info(p)
            durs.append(d)
            print("[%d/%d] skip %s (%.1fs)" % (i, len(lines), os.path.basename(p), d), flush=True)
            continue
        mp3 = p + ".mp3"
        asyncio.run(one(text, mp3))
        wav_tmp = p + ".tmp.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3,
                        "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", wav_tmp], check=True)
        os.replace(wav_tmp, p)
        os.remove(mp3)
        d, sr, *_ = wav_info(p)
        durs.append(d)
        print("[%d/%d] %.1fs — %s" % (i, len(lines), d, text[:20]), flush=True)
    return durs, sr


# ---------------------------------------------------------------- 主流程
def main():
    ap = argparse.ArgumentParser(description="一行一句稿 → 逐句旁白 + timing.json")
    ap.add_argument("script", help="一行一句的稿子 txt")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--engine", choices=["qwen3tts", "edge"], default="qwen3tts")
    ap.add_argument("--device", default="cpu", help="qwen3tts: cpu / cuda:0")
    ap.add_argument("--model", default="", help="qwen3tts: Qwen3-TTS 模型目录（如 ~/Qwen3-TTS/models/Qwen3-TTS-12Hz-0.6B-Base）")
    ap.add_argument("--ref-audio", default="", help="参考录音（3–60 秒；建议 10 秒左右就够）")
    ap.add_argument("--ref-text", default="", help="参考录音的逐字文字")
    ap.add_argument("--ref-text-file", default="", help="参考录音文字存成的 txt（utf-8）")
    ap.add_argument("--lang", default="Chinese")
    ap.add_argument("--voice", default="zh-CN-YunxiNeural", help="edge 引擎的音色")
    ap.add_argument("--gap", type=float, default=GAP_DEFAULT, help="句间停顿秒数")
    ap.add_argument("--force", action="store_true", help="忽略已有 wav，全部重做")
    args = ap.parse_args()

    lines = read_script(args.script)
    if not lines:
        raise SystemExit("稿子是空的：%s" % args.script)
    os.makedirs(args.out, exist_ok=True)
    files = [os.path.join(args.out, "%02d.wav" % i) for i in range(1, len(lines) + 1)]

    if args.engine == "qwen3tts":
        if not args.model:
            raise SystemExit("克隆引擎要 --model（Qwen3-TTS 模型目录，见 references/qwen3-tts-setup.md）")
        if not args.ref_audio:
            raise SystemExit("克隆引擎要 --ref-audio（3–60 秒参考录音，建议 ~10 秒）")
        durs, sr = synth_qwen(lines, files, args, args.out)
    else:
        durs, sr = synth_edge(lines, files, args, args.out)

    tp, timing = write_timing(args.out, lines, files, durs, args.gap)
    fp, total = build_full(args.out, files, sr, args.gap)
    print("done: %d lines, %.1fs total" % (len(lines), total), flush=True)
    print("timing:", tp, flush=True)
    print("full  :", fp, flush=True)


if __name__ == "__main__":
    main()

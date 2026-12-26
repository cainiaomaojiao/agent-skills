---
name: narration-subtitle-sync
description: 把「一行一句」的稿子变成旁白音频和严丝合缝对齐的字幕时间轴：逐句合成（Qwen3-TTS 声音克隆 / edge-tts）→ 量每句 wav 的真实时长 → timing.json → 转 SRT/ASS → ffmpeg 烧进视频；真人整段录音走 faster-whisper 输出同一份 timing.json。当用户说「给这篇配个旁白」「字幕和声音对上」「做个字幕时间轴」「生成 SRT」「字幕烧进视频」「配音 + 字幕」「旁白对齐字幕」，或手上有逐句 wav 要时间轴、有整段录音要字幕时使用。Use whenever the user wants narration audio whose subtitles line up exactly — voice-cloned TTS or a human recording, from script to SRT to burned-in subtitles.
license: MIT
compatibility: Windows/macOS/Linux；Python 3.10+；ffmpeg。克隆路径需已部署 Qwen3-TTS（见 references/qwen3-tts-setup.md）；真人路径需 faster-whisper；备用引擎需 edge-tts
metadata:
  author: 菜鸟妈妈姐
  version: "0.1.0"
  repository: https://github.com/cainiaomaojiao/claude-skills
---

# 旁白配音 + 字幕对齐（narration-subtitle-sync）

## Overview

**字幕和旁白对得上，靠的是「量」不是「估」**：一行一句的稿子 → 每句生成一个 wav → 时间轴 = 每个 wav 的真实时长累加 → `timing.json` → `.srt`/`.ass` → 可烧进视频。真人整段录音走 faster-whisper 推时间，也吐同一份 `timing.json`，后面步骤一字不用改。

## When to Use

**用**：
- 用户有「一行一句」的稿子，要**配音 + 字幕**
- 用 AI 克隆声音（Qwen3-TTS 等 TTS）做了逐句配音，要字幕时间轴
- 已有逐句 wav（任何工具做的），要 `.srt`
- 真人录了一整段旁白，要文字 + 时间戳
- 有视频和字幕后，要把字幕**烧进画面**

**不用**（去做别的，别硬套本 skill）：
- 只要一段配音、不要字幕 → 直接跑 TTS 即可（`scripts/make_narration.py` 仍能出成品 `full.wav`）
- 写稿 / 改稿 / 选题 / 画面 / 数字人 / 对口型 / 图文卡片排版 → 不归这里

## Quick Reference

先看手上有什么，再选路：

| 手上有什么 | 走哪条路 | 跑什么 |
|---|---|---|
| 一行一句稿子 + 要克隆声音 | A | `scripts/make_narration.py`（加 `--engine qwen3tts`） |
| 一行一句稿子 + 不挑声音 | A | `scripts/make_narration.py`（加 `--engine edge`） |
| 已有 `01.wav` `02.wav` … | C | `scripts/align_existing.py` |
| 一整段真人录音 | B | `scripts/whisper_timing.py` |
| `timing.json` | 转字幕 | `scripts/timing_to_srt.py` |
| 视频 + 字幕 | 烧字幕 | `scripts/burn_subs.py` |

```
稿子(一行一句) ──▶ 一句一个 wav ──▶ timing.json ──▶ .srt / .ass ──▶ 烧进视频
                                 └─(真人整段: whisper)─┘
```

## 应用条件（开工前对表）

| 需要 | A · 克隆 / TTS 逐句（主路径） | B · 真人整段录音 | C · 已有逐句 wav |
|---|---|---|---|
| 稿子 | 一行一句 txt | 可不要（转写文字当字幕） | 可选（不给就用文件名） |
| 声音 | 参考录音 3–60 秒（建议 ~10 秒）+ 逐字文字 | 一整段录音 | 已有 `01.wav`… |
| 环境 | 已部署 Qwen3-TTS（或 `--engine edge`） | faster-whisper + ffmpeg | 任意 Python |
| 工具 | Python、ffmpeg | Python、ffmpeg | Python |

缺哪个补哪个；显卡不稳就走 `--device cpu`（见 `references/pitfalls.md`）。

## 工作流 A：逐句配音 + 时间轴（主路径）

1. **拆稿**：一行一句（≤ ~25 字，逗号可断），存 `script.txt`（空行、`#` 开头忽略）。参考 `examples/script.example.txt`。
2. **参考录音**（仅克隆要）：16k 单声道 wav + 逐字 `ref_short.txt`，**参考截到 ~10 秒**，文字和录音一字不差（步骤见 `references/qwen3-tts-setup.md`）。
3. **合成**（A3）→ 4. **转字幕**（A4）→ 5. **烧字幕**（A5）：见下面完整例子。

### 完整可跑的例子

```bash
# 装好之后的位置（在仓库里就是 skills/narration-subtitle-sync）
SKILL=~/.claude/skills/narration-subtitle-sync
# 克隆路径：用装了 qwen-tts 的那个 python（Windows 是 <venv>/Scripts/python.exe）
PY=~/Qwen3-TTS/venv/bin/python

mkdir -p work && cd work
cp "$SKILL/examples/script.example.txt" script.txt

# A3 合成：一行一句 → 01.wav… + full.wav + timing.json
"$PY" "$SKILL/scripts/make_narration.py" script.txt --out out/demo \
  --engine qwen3tts --device cpu \
  --model ~/Qwen3-TTS/models/Qwen3-TTS-12Hz-0.6B-Base \
  --ref-audio ref_short.wav \
  --ref-text-file ref_short.txt

# A4 转字幕
python "$SKILL/scripts/timing_to_srt.py" out/demo/timing.json out/demo/subtitles.srt

# A5 烧进视频（有视频才要）
python "$SKILL/scripts/burn_subs.py" video.mp4 out/demo/subtitles.srt out/demo/video_subbed.mp4
```

**产出**（`out/demo/`）：

```
01.wav … 05.wav   逐句（16-bit PCM 单声道）
full.wav          整篇（句间 --gap，默认 0.35s）
timing.json       [{i, text, start, end, dur}, …]
subtitles.srt     （A4 产出）
```

**没装 Qwen3-TTS 也能先跑通**（edge-tts，在线 TTS，`pip install edge-tts`）：

```bash
python "$SKILL/scripts/make_narration.py" script.txt --out out/demo --engine edge
python "$SKILL/scripts/timing_to_srt.py" out/demo/timing.json out/demo/subtitles.srt
```

## 工作流 B：真人整段录音

```bash
# 用装了 faster-whisper 的 python（pip install faster-whisper）
python "$SKILL/scripts/whisper_timing.py" recording.m4a --out out/rec/timing.json --model small --lang zh
```

1. 校对 `timing.json` 里的 `text`（同音错字难免）→ **只改文字，时间别动**
2. 之后同 A 的 A4（转字幕）、A5（烧字幕）

> 真人也可以**一句一句录**（每句一个文件）→ 走工作流 C，最准，不用 whisper。

## 工作流 C：已有逐句 wav

```bash
python "$SKILL/scripts/align_existing.py" out/demo --script script.txt
```

读目录里 `01.wav` `02.wav` … 的真实时长，累加出 `timing.json`（`--gap` 默认 0.35，`--out` 可改输出路径）。

## 常见操作

- **重做某一句**：删掉 `out/demo/07.wav` → 重跑 A3（已有 wav 自动跳过；`--force` 全部重做），后面的时间自动重排
- **改字幕错字**：改 `timing.json` 的 `text`，时间不动
- **整体提前/推后**：`scripts/timing_to_srt.py` 加 `--shift -0.05`（负 = 提前 50ms）
- **换 TTS**：任何「一句一个 wav」的输出交给 `scripts/align_existing.py`
- **句间停顿**：`--gap 0.5`（默认 0.35）

## 脚本清单

| 脚本 | 干什么 | 要哪个 python |
|---|---|---|
| `scripts/make_narration.py` | 稿 → 逐句 wav + `full.wav` + `timing.json`（qwen3tts / edge） | 装 qwen-tts 的（克隆）；系统 python（edge） |
| `scripts/align_existing.py` | 已有逐句 wav → `timing.json` | 任意 Python |
| `scripts/whisper_timing.py` | 真人整段录音 → whisper → `timing.json` | 装 faster-whisper 的 |
| `scripts/timing_to_srt.py` | `timing.json` → `.srt` / `.ass` | 任意 Python |
| `scripts/burn_subs.py` | ffmpeg 把字幕烧进视频 | 任意 Python + ffmpeg |

## Common Mistakes

- ❌ 先整段合成再按字数切时间 → 靠估，必错位。✅ 一句一个 wav，时间**量**出来。
- ❌ 参考音频给 20–30 秒 → 6GB 卡显存爆、`GPU is lost`（要重启电脑）。✅ 截 ~10 秒 + 一句一生成；不放心 `--device cpu`。
- ❌ `ref_text` 凭印象写 → 克隆语气怪。✅ whisper 转写后逐字核对。
- ❌ 音频路径直接喂 faster-whisper → `av` 版本不兼容报错。✅ 用 `scripts/whisper_timing.py`。
- ❌ Windows 直接 `ffmpeg -vf subtitles=C:\a\b.srt` → 冒号/中文炸。✅ 用 `scripts/burn_subs.py`。
- ❌ whisper 中文直接当字幕 → 同音错字。✅ 校对 `text`；模型用 `small` 以上（`tiny` 会乱）。
- ❌ 重定向抓脚本的中文输出 → Windows GBK 终端 `UnicodeEncodeError`。✅ 让脚本写 utf-8 文件。
- ❌ 自己在 `start` 上再加句间停顿 → 双重停顿。✅ `start` 已含 `--gap`。

## 验证状态

- **已验证**（Windows 11 + Python 3.12 实测）：`make_narration.py`（qwen3tts 逐句 CPU、edge）、`align_existing.py`、`whisper_timing.py`、`timing_to_srt.py`（srt / ass / `--shift`）、`burn_subs.py`。
- **部分验证**：`--device cuda`（6GB 显存克隆长句会 GPU lost，见 `references/pitfalls.md`，推荐 `--device cpu`）；`--gap` 非默认值。
- **未验证**：macOS / Linux 上的实跑（脚本只用标准库 + ffmpeg，理论上跨平台）。

## 参考文件

- `references/timing-format.md` —— `timing.json` 字段与改稿规则
- `references/qwen3-tts-setup.md` —— 本地克隆环境怎么搭（模型、参考录音、CPU/GPU）
- `references/pitfalls.md` —— 踩过的坑（照做清单）

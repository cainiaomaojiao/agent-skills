# Qwen3-TTS 本地部署（声音克隆用）

> 只有走「克隆声音」这条路才需要。不想装：`--engine edge`（在线 TTS）或 `scripts/align_existing.py`（已有 wav）。
> 下面的路径都是示意，换成你自己的目录。

## 机器要求

| 项 | 建议 |
|---|---|
| Python | **3.12**（单独建 venv） |
| 显卡 | 6GB 显存能跑 0.6B 模型（参考 5 秒时峰值 2.35GB）；**没显卡也能跑 CPU**（见下） |
| 内存 | 16GB 够 |
| 硬盘 | ~10GB（venv 5G + 模型 3G + 临时 wheels 2.7G，wheels 可删） |
| 模型 | `Qwen3-TTS-12Hz-0.6B-Base`（2.4G）+ `Qwen3-TTS-Tokenizer-12Hz`（651M） |

## 安装（Windows 实测；Linux/macOS 把 `venv/Scripts/` 换成 `venv/bin/`）

```bash
mkdir ~/Qwen3-TTS && cd ~/Qwen3-TTS
python -m venv venv
# 1) PyTorch：照官方指令选版本；国内下载慢可用镜像轮子（如 https://mirror.sjtu.edu.cn/pytorch-wheels/cu128/）
#    纯 CPU 机器装 CPU 版 torch 即可
venv/Scripts/pip install torch torchaudio
# 2) qwen-tts + modelscope
venv/Scripts/pip install -U qwen-tts modelscope -i https://pypi.tuna.tsinghua.edu.cn/simple
# 3) 模型（ModelScope 国内直连，快）
venv/Scripts/modelscope.exe download --model Qwen/Qwen3-TTS-12Hz-0.6B-Base --local_dir ~/Qwen3-TTS/models/Qwen3-TTS-12Hz-0.6B-Base
venv/Scripts/modelscope.exe download --model Qwen/Qwen3-TTS-Tokenizer-12Hz --local_dir ~/Qwen3-TTS/models/Qwen3-TTS-Tokenizer-12Hz
```

## 合成（API 核心）

```python
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

model = Qwen3TTSModel.from_pretrained(
    "~/Qwen3-TTS/models/Qwen3-TTS-12Hz-0.6B-Base",
    device_map="cuda:0",        # 没显卡 / 显存不够： "cpu"
    dtype=torch.bfloat16,       # CPU 用 torch.float32
)
wavs, sr = model.generate_voice_clone(
    text="这一句要念的话",
    language="Chinese",
    ref_audio="ref_short.wav",  # 参考录音：16k 单声道 wav，~10 秒
    ref_text="参考录音的逐字文字",
)
sf.write("out.wav", wavs[0], sr)
```

（`scripts/make_narration.py` 已经把这个流程包好，一般不用自己写。）

## 参考录音怎么准备

1. 手机录 30 秒~1 分钟（安静房间、正常语速，**照稿念**）
2. 转 16k 单声道 wav：`ffmpeg -i sample.m4a -ac 1 -ar 16000 -c:a pcm_s16le ref.wav`
3. 用 whisper 转出文字（`scripts/whisper_timing.py`）→ **人工校对**存成 `ref.txt`
   （必须和录音**逐字对应**，错字多了克隆语气会怪）
4. **截短到 ~10 秒**：太长（20 秒以上）在 6GB 卡上解码会把显存撑爆 → GPU 掉线
   `ffmpeg -i ref.wav -t 10.9 -c:a pcm_s16le ref_short.wav`
5. 把截短那段对应的文字存成 `ref_short.txt`（和截短后的音频逐字对应）

## CPU 也能跑（没显卡 / 显卡不稳）

- `--device cpu`，模型 dtype 用 `torch.float32`
- 实测（16 线程 CPU）：模型加载约 3 秒，**生成速度 ≈ 音频时长的 4 倍速**
  （5 秒音频约 20 秒；3 秒音频约 13 秒）→ 1 分钟旁白约 4 分钟
- 缺点：慢；优点：不碰显卡，绝不会把 GPU 弄掉线

## 许可

Qwen3-TTS 是 Apache-2.0（可商用）。**模型权重不要塞进 git 仓库**，让用户自己从 ModelScope 下。

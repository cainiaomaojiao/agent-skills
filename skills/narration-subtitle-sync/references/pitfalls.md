# 踩过的坑 → 下次照做

每条：**症状 / 原因 / 照做**。遇到对应症状，直接按「照做」办。

## 1. 显存爆 → 显卡掉线（`GPU is lost`，只能重启电脑）

- 症状：`torch.AcceleratorError: CUDA error: unknown error`；之后 `nvidia-smi` 报
  `GPU is lost. Reboot the system to recover this GPU`。
- 原因：小显存（6GB 级）扛不住长序列解码（长参考音频 + 长句）；显存越界后被系统把卡踢下线。
- 照做：
  - 参考音频**截到 ~10 秒**：`ffmpeg -i ref.wav -t 10.9 -c:a pcm_s16le ref_short.wav`
  - **一句一生成**（`make_narration.py` 本来就是），单句别超过 ~25 字
  - 显存 ≤ 6GB 或想稳 → 直接 `--device cpu`（慢约 4 倍，不碰显卡）

## 2. 生成中途强杀进程 → 显存卡死

- 别在生成中途强杀；断了先 `nvidia-smi` 看卡还在不在，不在了只能重启。

## 3. faster-whisper 报 `av` 版本不兼容

- 症状：`av.open() got an unexpected keyword argument 'metadata_errors'`
- 照做：**不要直接把音频路径交给 faster-whisper**。用 `scripts/whisper_timing.py`：
  它先用 ffmpeg 转 16k 单声道 wav，再用标准库 `wave` 读成 numpy 数组喂 `model.transcribe()`。

## 4. whisper 中文转写 + 国内下载模型

- 直连 huggingface 超时 → 设 `HF_ENDPOINT=https://hf-mirror.com`（脚本默认已设）
- 中文用 `small` 以上；`tiny` 会出繁体/乱字
- 转写文字有同音错字 → **人工校对，只改 `timing.json` 里的 `text`，不动时间**

## 5. Windows 终端打印中文炸

- 症状：把 python 输出重定向到文件时 `UnicodeEncodeError`（GBK 编码遇上特殊字符）
- 照做：让脚本把中文**写进文件**（`io.open(..., encoding="utf-8")`），别靠 `print` 抓输出。

## 6. 参考文本和录音对不上

- 症状：克隆出来语气怪、吞字、念错。
- 原因：`ref_text` 有错字（同音字最常见）。
- 照做：用 whisper 转写后**逐句核对**；参考音频截短后，文字也要跟着改成那一段的。

## 7. 句间停顿

- `--gap 0.35` 是默认；想"电台感"用 0.5，想紧凑用 0.2。
- `timing.json` 的 `start` 已经含了停顿，**不要自己再加**。

## 8. 烧字幕（Windows）路径带冒号 / 中文

- 症状：ffmpeg `subtitles=` 滤镜遇到 `C:\...` 报错。
- 照做：用 `scripts/burn_subs.py` —— 它先把字幕拷到临时目录，在临时目录里用相对文件名调 ffmpeg。

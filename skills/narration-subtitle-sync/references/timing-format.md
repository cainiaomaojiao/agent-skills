# timing.json 的格式

## 字段

| 字段 | 意思 |
|---|---|
| `i` | 第几句（从 1 开始） |
| `text` | 这句的文字（**改错字只改这里，时间别动**） |
| `start` | 开始时间（秒，从 0 起，3 位小数） |
| `end` | 结束时间（秒） |
| `dur` | 这句自己多长（秒）= end - start |

## 例子

```json
[
 { "i": 1, "text": "你有没有过这种时候？", "start": 0.0, "end": 1.84, "dur": 1.84 },
 { "i": 2, "text": "闹钟响了第三遍，人还在床上。", "start": 2.19, "end": 5.02, "dur": 2.83 },
 { "i": 3, "text": "不是不想起，是不知道起来干什么。", "start": 5.37, "end": 8.44, "dur": 3.07 }
]
```

（`start` 之间差的那 0.35 秒就是句间停顿 `--gap`。）

## 怎么来的

- **克隆 / 逐句 TTS**：`scripts/make_narration.py` 每写完一个 `NN.wav` 就记它的真实时长，累加出来的。
- **已有逐句 wav**：`scripts/align_existing.py` 用 `wave` 读 wav 头算的。
- **真人整段**：`scripts/whisper_timing.py` 用 faster-whisper 的分段起始/结束。

## 谁用它

- `scripts/timing_to_srt.py` → `.srt` / `.ass`
- 自己写视频脚本时当字幕时间表：第 i 句在 `start` 出现、`end` 消失。

## 改稿原则

- 改文字：只改 `text`（长度变了一点不影响时间——字幕按时间显示）
- 想挪时间：`scripts/timing_to_srt.py ... --shift -0.05`（整条提前 50 毫秒），不建议逐句手改
- 想改某一句的声音：删对应 `NN.wav` 重跑 `make_narration.py`（其余跳过，时间自动重算）

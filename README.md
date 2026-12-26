# 菜鸟妈妈姐的 Claude Skills

给 AI agent（Claude Code 等）用的开源 skills 合集，作者 **菜鸟妈妈姐** · [github.com/cainiaomaojiao](https://github.com/cainiaomaojiao)。

**`narration-subtitle-sync`** —— 把「一行一句」的稿子变成 **旁白音频 + 严丝合缝对齐的字幕**：逐句合成 → 量真实时长 → `timing.json` → `.srt`/`.ass` → 烧进视频。**专治字幕和声音对不上。**

## 仓库里有啥

| Skill | 解决什么问题 | 适合谁 |
|---|---|---|
| [narration-subtitle-sync](skills/narration-subtitle-sync/SKILL.md) | 旁白配音 + 字幕时间轴 + 烧字幕。克隆声音逐句配音最准；真人整段录音走 whisper 出同一份时间轴 | 做口播 / 短视频 / 知识视频，用 AI 配音或自己录音、字幕老对不上的人 |

以后加了新 skill，就往上加一行。

## 目录结构

```
claude-skills/
├── README.md                        # 你正在看的
├── LICENSE                          # MIT
├── .claude-plugin/
│   ├── marketplace.json             # /plugin marketplace add 用
│   └── plugin.json                  # 插件清单（skills 指向 ./skills）
└── skills/
    └── narration-subtitle-sync/
        ├── SKILL.md                 # 给 AI agent 看的说明（必需）
        ├── references/              # 参考资料（按需读）
        │   ├── timing-format.md
        │   ├── qwen3-tts-setup.md
        │   └── pitfalls.md
        ├── scripts/                 # 可执行脚本
        │   ├── make_narration.py
        │   ├── align_existing.py
        │   ├── whisper_timing.py
        │   ├── timing_to_srt.py
        │   └── burn_subs.py
        └── examples/
            └── script.example.txt
```

## 安装

任选一种。**方式 3 在本机实测过**（skill 已这样装好并用过）；1 / 2 / 4 按 Claude Code 插件与 skills 规范写的，**未验证**。

### 方式 1：npx skills（一条命令，未验证）

```bash
# 装全部 skill
npx skills add cainiaomaojiao/claude-skills --all

# 只装这一个
npx skills add cainiaomaojiao/claude-skills --skill narration-subtitle-sync

# 看仓库里有哪些 skill
npx skills add cainiaomaojiao/claude-skills --list
```

> 在 agent 会话里跑（非交互）时，可能只装到通用的 `.agents/skills/`，Claude Code 不读那里——加 `-a claude-code`：
> `npx skills add cainiaomaojiao/claude-skills --skill narration-subtitle-sync -a claude-code`

### 方式 2：Claude Code 插件（未验证）

```bash
# 在 Claude Code 里
/plugin marketplace add cainiaomaojiao/claude-skills
/plugin install cainiaomaojiao-skills@claude-skills
```

非交互环境（web / CI 等没有 `/plugin` 的地方）等价命令：

```bash
claude plugin marketplace add cainiaomaojiao/claude-skills
claude plugin install cainiaomaojiao-skills@claude-skills
```

### 方式 3：git clone 后复制（已实测）

```bash
git clone https://github.com/cainiaomaojiao/claude-skills.git

# macOS / Linux
cp -r claude-skills/skills/narration-subtitle-sync ~/.claude/skills/

# Windows（PowerShell）
xcopy claude-skills\skills\narration-subtitle-sync "%USERPROFILE%\.claude\skills\narration-subtitle-sync" /E /I
```

装完重启 / 新开一个 Claude Code 会话就能触发。

### 方式 4：下载 ZIP（未验证）

GitHub 页面 → **Code → Download ZIP** → 解压 → 把 `skills/narration-subtitle-sync/` 整个文件夹放进 `~/.claude/skills/`。

## 用法示例

| 你说 | agent 做什么 |
|---|---|
| “给这篇配个旁白，用我克隆的声音，顺便把字幕时间轴做出来” | 读 `SKILL.md` → 拆稿成 `script.txt` → 用 Qwen3-TTS 逐句克隆合成 `01.wav…` + `full.wav` + `timing.json` → 转 `subtitles.srt` |
| “这是我录的一整段旁白，帮我出字幕” | 用 `whisper_timing.py` 转写 + 出 `timing.json` → 提醒你校对同音错字（只改 text）→ 转 `.srt` |
| “我这里有每句一个 wav，帮我做个字幕时间轴” | 用 `align_existing.py` 量每个 wav 的真实时长 → `timing.json` |
| “把这个视频的字幕烧进去” | 用 `burn_subs.py` 调 ffmpeg 出硬字幕视频 |
| “字幕整体早了 50 毫秒” | `timing_to_srt.py --shift 0.05` 重新生成 |

**为什么对得上**：不估时间，**量**时间。每句单独一个音频文件，第 N 句的 `start` = 前面所有句子真实时长之和（+ 0.35 秒句间停顿）。改一句只要删掉它重跑，后面时间自动重排。

## 依赖和限制

**必须**：Python 3.10+、ffmpeg。

**可选（按路径）**：

| 路径 | 还需要 | 说明 |
|---|---|---|
| 克隆声音逐句配音 | 已部署 [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)（步骤见 `skills/narration-subtitle-sync/references/qwen3-tts-setup.md`）+ 3–60 秒参考录音 + 它的逐字文字 | **CPU 也能跑**（慢约 4 倍，不依赖显卡）；6GB 显存直接跑 GPU 容易掉卡，见 pitfalls |
| 普通 TTS（不用克隆） | `pip install edge-tts` | 微软在线 TTS，需要联网，零配置 |
| 真人整段录音 | `pip install faster-whisper` | 转写有同音错字，要人工校对文字（时间别动） |

**平台**：Windows / macOS / Linux（脚本只用标准库 + ffmpeg；Windows 的路径/编码坑已在脚本里处理，见 `references/pitfalls.md`）。macOS / Linux 未实跑验证；本仓在 Windows 11 + Python 3.12 上实测通过。

**它不做什么**：写稿 / 改稿 / 选题、AI 画面 / 数字人 / 对口型、图文卡片排版。模型权重不进仓库（Qwen3-TTS 为 Apache-2.0，模型自己去 ModelScope 下）。

## 验证状态

- 已验证：`make_narration.py`（qwen3tts 逐句 CPU、edge）、`align_existing.py`、`whisper_timing.py`、`timing_to_srt.py`（srt / ass / `--shift`）、`burn_subs.py`。
- 部分验证：`--device cuda`（6GB 显存克隆长句会 GPU lost，推荐 `--device cpu`）；`--gap` 非默认值。
- 未验证：`npx skills` / `/plugin marketplace` 安装方式；macOS / Linux 实跑。

## Contributing

发现坑、想加新 skill → 直接开 Issue / PR。新 skill 放到 `skills/<skill-name>/`，`SKILL.md` 的 `name` 要和文件夹名一致。

## License

[MIT](LICENSE)。使用 Qwen3-TTS 时另须遵循其 Apache-2.0 许可。

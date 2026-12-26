# 菜鸟妈妈姐的 Agent Skills

给 AI agent（Claude Code 等）用的开源 skills 合集，作者 **菜鸟妈妈姐** · [github.com/cainiaomaojiao](https://github.com/cainiaomaojiao)。

**`narration-subtitle-sync`** —— 把「一行一句」的稿子变成 **旁白音频 + 严丝合缝对齐的字幕**：逐句合成 → 量真实时长 → `timing.json` → `.srt`/`.ass` → 烧进视频。**专治字幕和声音对不上。**

**`video-style-library`** —— 把参考视频里的**画风**拆成一张张可复用的风格卡（画风类型 / 造型 / 笔触与质感 / 光影 / 配色 / 氛围 + 画风提示词 + 3–5 秒 GIF 预览），归档到 `cards.json` 并生成可离线打开的 HTML 风格图鉴。**只收画风，不混景别、运镜、卡点。**

**English:** `narration-subtitle-sync` turns a script into narration audio with perfectly aligned subtitles (TTS / voice cloning / whisper → SRT/ASS → burned-in). `video-style-library` turns a reference video's visual style into reusable style cards, style prompts and an offline HTML style atlas (GIF previews, color palettes, art-direction specs).

**Keywords:** Claude skills · agent skills · Claude Code plugin · DeepSeek Harness · TTS · voice cloning · subtitle alignment · SRT · ASS · ffmpeg · video style analysis · art direction · style card · style prompt · style atlas · offline HTML · moodboard

## 仓库里有啥

| Skill | 解决什么问题 | 适合谁 |
|---|---|---|
| [narration-subtitle-sync](skills/narration-subtitle-sync/SKILL.md) | 旁白配音 + 字幕时间轴 + 烧字幕。克隆声音逐句配音最准；真人整段录音走 whisper 出同一份时间轴 | 做口播 / 短视频 / 知识视频，用 AI 配音或自己录音、字幕老对不上的人 |
| [video-style-library](skills/video-style-library/SKILL.md) | 从参考视频提取画风六维和可复用画风提示词，剪 3–5 秒 GIF 预览，写成风格卡并生成离线 HTML 图鉴 | 想攒自己的画风参考库、做 AI 图/视频找不到画风词、嫌弃景别和运镜混进“风格”里的人 |

以后加了新 skill，就往上加一行。

## 目录结构

```
agent-skills/
├── README.md                        # 你正在看的
├── LICENSE                          # MIT
├── .claude-plugin/
│   ├── marketplace.json             # /plugin marketplace add 用
│   └── plugin.json                  # 插件清单（skills 指向 ./skills）
└── skills/
    ├── narration-subtitle-sync/
    │   ├── SKILL.md                 # 给 AI agent 看的说明（必需）
    │   ├── references/              # 参考资料（按需读）
    │   │   ├── timing-format.md
    │   │   ├── qwen3-tts-setup.md
    │   │   └── pitfalls.md
    │   ├── scripts/                 # 可执行脚本
    │   │   ├── make_narration.py
    │   │   ├── align_existing.py
    │   │   ├── whisper_timing.py
    │   │   ├── timing_to_srt.py
    │   │   └── burn_subs.py
    │   └── examples/
    │       └── script.example.txt
    └── video-style-library/
        ├── SKILL.md                 # 给 AI agent 看的说明（必需）
        ├── references/              # 画风提取指南 + rea-video 依赖说明
        │   ├── style-extraction.md
        │   └── rea-video-notes.md
        ├── scripts/                 # 可执行脚本
        │   ├── init_library.py
        │   ├── make_preview.py
        │   └── build_library.py
        └── assets/                  # 模板 + 原创示例
            ├── template.html
            ├── cards.example.json
            └── example-poster.svg
```

## 安装

任选一种。**方式 1、方式 3 已实测**；方式 2、4 按 Claude Code 插件与 skills 规范写的，**未验证**。

本仓库所有 skill 都用同一套安装方式：把 `skills/<name>/` 整个文件夹复制到 `~/.claude/skills/`（Claude Code）或 `~/.dsh/skills/`（DeepSeek Harness）；DSH 也支持项目级 `.dsh/skills/`。下面的例子用 `narration-subtitle-sync`，要装 `video-style-library` 时把文件夹名换成 `video-style-library` 即可。

### 方式 1：npx skills（一条命令，已实测）

> 实测环境：Windows，`skills` CLI 1.12.2（2026-12-26）。`--list`、`--skill video-style-library -a claude-code -y`、`--all -y` 均成功。

```bash
# 装全部 skill
npx skills add cainiaomaojiao/agent-skills --all

# 只装这一个
npx skills add cainiaomaojiao/agent-skills --skill narration-subtitle-sync

# 只装画风图鉴
npx skills add cainiaomaojiao/agent-skills --skill video-style-library

# 看仓库里有哪些 skill
npx skills add cainiaomaojiao/agent-skills --list
```

> 在 agent 会话里跑（非交互）时，加 `-y`；只装到 Claude Code 就再加 `-a claude-code`：
> `npx skills add cainiaomaojiao/agent-skills --skill video-style-library -a claude-code -y`

### 方式 2：Claude Code 插件（未验证）

```bash
# 在 Claude Code 里
/plugin marketplace add cainiaomaojiao/agent-skills
/plugin install cainiaomaojiao-skills@agent-skills
```

非交互环境（web / CI 等没有 `/plugin` 的地方）等价命令：

```bash
claude plugin marketplace add cainiaomaojiao/agent-skills
claude plugin install cainiaomaojiao-skills@agent-skills
```

### 方式 3：git clone 后复制（已实测）

```bash
git clone https://github.com/cainiaomaojiao/agent-skills.git

# macOS / Linux
cp -r agent-skills/skills/narration-subtitle-sync ~/.claude/skills/
cp -r agent-skills/skills/video-style-library ~/.claude/skills/   # 也可以放 ~/.dsh/skills/

# Windows（PowerShell）
xcopy agent-skills\skills\narration-subtitle-sync "%USERPROFILE%\.claude\skills\narration-subtitle-sync" /E /I
xcopy agent-skills\skills\video-style-library "%USERPROFILE%\.claude\skills\video-style-library" /E /I
# DSH 把 %USERPROFILE%\.claude\skills 换成 %USERPROFILE%\.dsh\skills（或项目内 .dsh\skills）
```

装完重启 / 新开一个 Claude Code 会话就能触发。

### 方式 4：下载 ZIP（未验证）

GitHub 页面 → **Code → Download ZIP** → 解压 → 把 `skills/<skill-name>/`（例如 `narration-subtitle-sync` 或 `video-style-library`）整个文件夹放进 `~/.claude/skills/`（DeepSeek Harness 放 `~/.dsh/skills/`）。

## 用法示例

| 你说 | agent 做什么 |
|---|---|
| “给这篇配个旁白，用我克隆的声音，顺便把字幕时间轴做出来” | 读 `SKILL.md` → 拆稿成 `script.txt` → 用 Qwen3-TTS 逐句克隆合成 `01.wav…` + `full.wav` + `timing.json` → 转 `subtitles.srt` |
| “这是我录的一整段旁白，帮我出字幕” | 用 `whisper_timing.py` 转写 + 出 `timing.json` → 提醒你校对同音错字（只改 text）→ 转 `.srt` |
| “我这里有每句一个 wav，帮我做个字幕时间轴” | 用 `align_existing.py` 量每个 wav 的真实时长 → `timing.json` |
| “把这个视频的字幕烧进去” | 用 `burn_subs.py` 调 ffmpeg 出硬字幕视频 |
| “字幕整体早了 50 毫秒” | `timing_to_srt.py --shift 0.05` 重新生成 |

**为什么对得上**：不估时间，**量**时间。每句单独一个音频文件，第 N 句的 `start` = 前面所有句子真实时长之和（+ 0.35 秒句间停顿）。改一句只要删掉它重跑，后面时间自动重排。

### video-style-library 用法示例

| 你说 | agent 做什么 |
|---|---|
| “把这条参考视频收进风格图鉴 / 攒一张风格卡” | 读 `skills/video-style-library/SKILL.md` → 用 rea-video 或抽帧取证 → 亲自看图提炼画风六维 → 剪 3–5 秒 GIF + 封面 → 写 `cards.json` → `build_library.py` 生成 `index.html` |
| “这个视频画风比较杂，帮我分开攒卡” | 按画风归并：同一种画风一张卡，明显混合两种以上画风才拆多张；景别、运镜、卡点不写进风格卡，留给动效库 |
| “反推这个画风的提示词，我想用同样风格生成新画面” | 从画面提炼可复用的画风块（画风媒介 + 造型 + 笔触质感 + 光影 + 配色 + 氛围），主体另写；说明反推的是复现规格，不是原片原词 |
| “打开我的风格图鉴” | 跑 `python scripts/build_library.py <库目录>` 重新生成，然后打开 `<库目录>/index.html`（离线） |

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

### video-style-library 的依赖和限制

**必须**：Python 3.10+（`init_library.py` / `build_library.py` 只用标准库）；生成预览 GIF 需要 `ffmpeg` 在 PATH。

**可选**：[rea-video](https://github.com/JuneYaooo/rea-video) CLI（Apache-2.0，外部依赖，**未打包进本仓库**）+ `ffmpeg/ffprobe`，用于自动切镜、抽帧和结构化拆解；VLM 或能看图的 agent 用于逐镜复核（未配置也可以人工看关键帧提取画风）。Windows 上 rea-video 的缓存/临时目录权限注意事项见 `skills/video-style-library/references/rea-video-notes.md`。

**平台**：Windows 11 + Python 3.14 + ffmpeg 9 上已验证；macOS / Linux **未验证**。页面生成和脚本做了路径处理，但未在 macOS/Linux 实跑。

**它不做什么**：景别 / 运镜 / 转场 / 卡点 / 节奏等动效库；视频生成或图片生成本身；对原片原始提示词的恢复（反推得到的是基于画面的复现规格，不是原片原词）。公开仓库不包含任何第三方视频帧、GIF 或角色素材；只带原创 SVG 占位示例。

## 验证状态

- 已验证：`make_narration.py`（qwen3tts 逐句 CPU、edge）、`align_existing.py`、`whisper_timing.py`、`timing_to_srt.py`（srt / ass / `--shift`）、`burn_subs.py`。
- 已验证（`video-style-library`，Windows）：`rea-video decompose` 轻量参数在 44 秒国风动态漫上跑通并产出报告/关键帧；看图手工提画风六维并写卡；ffmpeg 生成 3–5 秒 GIF + 封面；`init_library.py` + `build_library.py` 生成离线 `index.html` 并做数据/资源校验；离线页面用 Playwright 无头浏览器实测通过：搜索过滤、打开卡片、复制提示词、Esc 关闭，且无控制台报错。
- 未验证（`video-style-library`）：rea-video 的 VLM / 逐镜 review 全流程、macOS / Linux、普通桌面 Windows（无沙箱）安装运行。
- 部分验证：`--device cuda`（6GB 显存克隆长句会 GPU lost，推荐 `--device cpu`）；`--gap` 非默认值。
- 已验证（安装）：`npx skills`（v1.12.2，Windows）的 `--list`、`--skill <name> -a claude-code -y`、`--all -y`；两个 skill 已可在 skills.sh 查到（https://skills.sh/cainiaomaojiao/agent-skills）。安全审计：Agent Trust Hub / Socket 通过，Snyk 给两个 skill 标了 MEDIUM 提示（外部依赖 / 参考视频内容的间接提示注入风险，见各自 skills.sh 页面）。
- 未验证：Claude Code 插件 `/plugin marketplace` / `claude plugin` 安装方式；macOS / Linux 实跑。

## Contributing

发现坑、想加新 skill → 直接开 Issue / PR。新 skill 放到 `skills/<skill-name>/`，`SKILL.md` 的 `name` 要和文件夹名一致。

## License

[MIT](LICENSE)，版权人 菜鸟妈妈姐。使用 Qwen3-TTS 时另须遵循其 Apache-2.0 许可；使用 rea-video 时另须遵循其 Apache-2.0 许可（本仓库不包含其代码）。

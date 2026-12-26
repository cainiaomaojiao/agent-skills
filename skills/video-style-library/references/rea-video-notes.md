# rea-video 依赖说明（第三方，不是本 skill 的代码）

## 上游与许可

- 上游仓库：<https://github.com/JuneYaooo/rea-video>
- 许可：Apache-2.0。本 skill 只把 rea-video 当作**可选的外部工具依赖**调用，不包含、不改写、不再分发它的源码、skill 文档或报告样例。
- 本 skill 自己的代码、模板与示例素材归菜鸟妈妈姐，MIT。
- 如果不用 rea-video：有可看的视频帧和总览图也能手工完成画风提取（本流程早期就是用现成关键帧 + 人工看图跑的）；rea-video 的作用是自动切镜、抽帧、给出结构化时间线与证据。

## 已验证的轻量拆解命令（Windows 11 / Python 3.14 / ffmpeg 9 实测）

先按上游 README 安装 rea-video CLI。安装完成后，只做画面拆解、不做字幕/人声/包装层时：

```bash
rea-video decompose "<video-file>" -o "<output-dir>" --lang zh \
  --no-vlm --no-whole --no-ocr --no-packaging --no-stems --no-asr --no-moments --no-survey
```

实测在岳飞那条 44 秒国风动态漫上约 41 秒跑完，生成 `VIDEO.md`、`report.html`、`video/timeline.md`、`video/look.md`、`video/shots/*.md`、`storyboard.jpg` 和多张关键帧。

看过产出后，优先读 `VIDEO.md` → `video/timeline.md` → 代表镜头 `video/shots/<编号>.md`；它们可提供切镜时间、关键帧路径与逐镜描述，美术画风再由 agent 看图归纳。

## 没开 VLM 时不要照抄它的类型判断

`--no-vlm` 的确定性测量在动画上会误判，例如国风动态漫被标成“实拍还是 AI 待确认 94%”。未开 VLM 的结果只能当作切镜 / 抽帧 / 时间线证据：

- 不要用 `made_mix` 当作“已确认制作方式”。
- 要确认制作方式或逐镜细提示词：按 upstream 的 SKILL 做 `survey` → 逐镜看图填 `review_answers.json` → `review` / `apply-review`；或在配置好 VLM 后加 `--vlm` 重跑。
- 本 skill 会话中**没有实际跑过** VLM / review 全流程；这条路径标为**未验证**，以 upstream 当时的文档为准。
- 封面/风格卡提示词用眼睛看图写的，不要伪称是 rea-video 输出。

## Windows 受限沙箱的缓存 / 临时目录坑

在受限沙箱的 Windows 上实测遇到：

1. rea-video 默认会把模型下载到用户目录缓存（如 `~/.cache/rea-video`），不可写时会报 `PermissionError`。把 `REA_VIDEO_MODELS` 和 `REA_VIDEO_HOME` 指到当前进程可写的目录（例如工作区下的 `.rea-home`）可解决。
2. 它抽帧时会建 `rea_frames_*` 临时目录；在上游 `rea_video/media.py` 里 `tempfile.mkdtemp` 生成的目录在受限沙箱下子进程 ffmpeg 写入被拒（`Permission denied`）。本次在本机工作副本里把该临时目录改成普通 `mkdir` 后才跑通。**这是上游环境兼容问题，不是本 skill 自带的补丁**；普通桌面环境是否需要处理未验证。遇到时优先升级上游 / 提 issue，或在可写目录里运行。
3. 临时目录安全起见不要把 `REA_VLM_API_KEY` 等密钥写进任何仓库文件、卡片或提示词；需要 VLM 时用环境变量或上游的 `--env-file`，不要把 `.env` 提交进仓库。

## 验证状态

- 已验证（Windows）：上游 CLI `decompose` 轻量参数（见上）能产出 `VIDEO.md` 与报告和帧；看关键帧手工提取画风并写卡；`make_preview.py` 的 ffmpeg GIF/封面生成；`init_library.py` + `build_library.py` 生成离线页面。
- 未验证：VLM / 逐镜 review 流程、macOS / Linux、普通桌面 Windows（无沙箱）上的 rea-video 安装与运行；页面交互（浏览器点击、复制按钮）只做了脚本语法与静态资源检查，没有在真浏览器里跑。
- 所有第三方视频只用于本地分析，不要把它们放进公开仓库。

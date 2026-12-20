# my-skills

个人维护的通用 AI Agent Skills 集合。所有 skill 均采用通用的 `SKILL.md` 格式，不绑定特定 Agent，可直接复制到任意支持 Agent Skills 的工具中使用。

## Skills 目录

| Skill | 简介 |
| --- | --- |
| [`color-grading-card`](./color-grading-card/) | 将 Bilibili、YouTube 等平台（任意 `yt-dlp` 支持的站点）的调色 / 修图教程视频链接，转换为 1080px 宽（2x 高清 `2160px`）竖版暗房风学习卡片 PNG。 |

## `color-grading-card`

- **入口文件**：[`color-grading-card/SKILL.md`](./color-grading-card/SKILL.md)
- **适用场景**：Lightroom、ACR、Photoshop、DaVinci Resolve 等调色 / 后期教程视频，希望整理为带高清 Before/After 截图、矢量重绘参数滑块、直方图/流程图与配色色板的学习卡片。
- **环境依赖**：
  - Python 3 与 [`uv`](https://docs.astral.sh/uv/)（用于按需运行 `yt-dlp`、`opencv-python-headless`、`websocket-client`）
  - Google Chrome 或 Chromium（用于 headless 渲染 2x 长图）
  - 可选：支持多模态视频/图片读取的 Agent（若不支持原生视频输入，也可搭配本地转写与抽帧工具使用）
- **目录结构**：
  - `SKILL.md`：Skill 主说明与工作流
  - `references/design-system.md`：暗房风卡片设计规范（CSS Token、布局结构与滑块计算规则）
  - `scripts/fetch_video.py`：拉取视频元数据、轻量音视频流与 1080p 视频流
  - `scripts/extract_frames.py`：按时间戳截取 1080p 关键帧，支持归一化裁剪参数面板
  - `scripts/render_card.py`：通过 headless Chrome CDP 将 HTML 渲染为 2x PNG 并生成 3 张质检切片

## 使用方式

将对应 skill 目录复制到你所使用的 Agent 的 skills 目录中即可；例如：

```bash
git clone https://github.com/huanggomery/my-skills.git
cp -r my-skills/color-grading-card <YOUR_AGENT_SKILLS_DIR>/
```

之后直接向 Agent 提供调色教程视频链接并说明“把这期调色视频做成学习卡片”即可触发。

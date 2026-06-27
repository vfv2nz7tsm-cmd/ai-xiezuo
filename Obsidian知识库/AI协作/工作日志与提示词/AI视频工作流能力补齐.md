---
title: AI视频工作流能力补齐
date: 2026-06-09
tags:
  - Codex
  - 视频工作流
  - HyperFrames
  - Remotion
  - AI协作
---

# AI视频工作流能力补齐

一句话结论：已补齐 `video-use`、`seedance2-skill`、`videocut-skills`、`Generative Media Skills` 相关能力，并形成从脚本、分镜、提示词、生成、剪辑、字幕、包装到 MP4 渲染的统一视频工作流。

来源文件/输入：用户要求安装缺失视频 skills，并串成完整视频工作流。

成品路径：

- `~/Desktop/AI工作台/Codex能力建设/视频工作流/AI视频工作流_20260609.md`
- `~/Desktop/AI工作台/Codex能力建设/视频工作流/AI视频工作流_20260609.html`

关键口径：

- 文章/推文转视频优先 HyperFrames。
- 真人口播/采访剪辑优先 video-use + videocut + HyperFrames。
- 固定栏目批量制作优先 Remotion + HyperFrames。
- AI 短剧/广告优先 seedance2-skill/seedance-2 生成提示词，再用即梦/MuAPI 生成素材，最后剪辑包装。
- 大量玩法测试使用 Generative Media Skills 的 workflow/media/social 子 skill。

验证方式：

- `video-use` 已安装依赖并通过 helper help 检查。
- FFmpeg/FFprobe、HyperFrames、yt-dlp 可用。
- `~/.codex/skills` 当前可发现 201 个 `SKILL.md`。

后续可复用方式：以后用户给文章、推文、口播素材、采访素材或视频想法时，直接按该工作流分流，不再从工具名重新判断。

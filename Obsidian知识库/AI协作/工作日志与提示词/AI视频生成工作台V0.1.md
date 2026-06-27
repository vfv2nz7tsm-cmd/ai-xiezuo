---
title: AI视频生成工作台V0.1
date: 2026-06-10
---

## 一句话结论

Cursor 已落地可运行的本地「AI 视频生成工作台」V0.1：文字输入经 pipeline 生成脚本分镜与 HyperFrames 工程，并输出 preview/final MP4 与 report.html。

## 来源

- 任务包：`~/Desktop/AI工作台/Codex能力建设/视频工作流/视频生成工作台_Cursor实现任务包_20260610.md`
- 工程目录：`~/Desktop/AI工作台/Codex能力建设/视频工作流/video-workbench/`

## 成品路径

- 应用：`~/Desktop/AI工作台/Codex能力建设/视频工作流/video-workbench/`
- 任务输出示例：`~/Desktop/AI工作台/暂存/归档/20260610_视频工作流//jobs/20260610_004/`
- 启动：`npm run dev` → http://localhost:5173/

## 关键口径

- Skills 不直接网页调用；后端 pipeline + adapter（OpenAI / HyperFrames CLI / FFmpeg）
- V0.1 主链路：本地动效 MP4（HyperFrames + FFmpeg）
- 密钥只显示已配置/未配置，不进前端与 report 明文
- `VIDEO_WORKBENCH_OFFLINE=1` 可在无 OpenAI 网络时走本地模板验收

## 验证方式

```sh
cd ~/Desktop/AI工作台/Codex能力建设/视频工作流/video-workbench
npm run dev
# 页面输入中文活动文案 → 生成 → 检查 jobs/<jobId>/renders/final.mp4
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 jobs/<jobId>/renders/final.mp4
```

## 后续

- V0.2：MUAPI / Seedance 真实素材生成
- V0.3+：video-use、videocut、Remotion 栏目模板

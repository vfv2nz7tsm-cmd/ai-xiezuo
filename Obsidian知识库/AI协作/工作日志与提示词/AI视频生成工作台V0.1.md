---
title: AI视频生成工作台V0.1
date: 2026-06-10
---

## 一句话结论

V0.1 有两层：**正式工程**在 `Codex能力建设/视频工作流/video-workbench/`；**2026-07-01 mock 骨架**在 `暂存/video-workbench-mock/`（不接真实 API，验证 pipeline UI）。

## 来源

- 任务包：`~/Desktop/AI工作台/Codex能力建设/视频工作流/视频生成工作台_Cursor实现任务包_20260610.md`
- 正式工程：`~/Desktop/AI工作台/Codex能力建设/视频工作流/video-workbench/`
- **Mock 骨架（2026-07-01）：** `~/Desktop/AI工作台/暂存/video-workbench-mock/`

## 成品路径

| 版本 | 路径 | 启动 |
|------|------|------|
| 正式 V0.1 | `Codex能力建设/视频工作流/video-workbench/` | `npm run dev` → :5173 |
| Mock 骨架 | `暂存/video-workbench-mock/` | `npm install && npm run dev` → **http://127.0.0.1:5174** |

Mock 产出：`jobs/<jobId>/input.json`、`script.md`、`storyboard.json`、`report.html`（阶段 simulated，无真实 MP4）。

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

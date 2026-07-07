# AI 视频生成工作台（V0.1）

本地可运行的视频生产 Web App：文字输入 → 创意/脚本/分镜 → HyperFrames 工程 → MP4 渲染。

## 快速启动

```sh
cd /Users/sardguo/Desktop/AI工作台/Codex能力建设/video-workbench
cp .env.example .env
# 编辑 .env：填入 OPENAI_API_KEY，设置 OUTPUT_ROOT
npm install
npm run dev
```

浏览器打开：http://localhost:5173/

## 环境要求

- Node.js 22+
- FFmpeg / FFprobe（本机已装 Homebrew 版即可）
- `OPENAI_API_KEY`（生成创意/脚本/分镜）
- 项目已内置 `hyperframes` 依赖，无需全局安装

## 输出目录

默认：`/Users/sardguo/Desktop/AI工作台/暂存/视频生成工作台/jobs/<jobId>/`

每个任务包含：

```text
creative.json / script.md / storyboard.json
prompts/ / hyperframes/ / renders/preview.mp4 / renders/final.mp4 / report.html
```

## 离线模板模式

若本机暂时无法访问 OpenAI API，可在 `.env` 设置：

```env
VIDEO_WORKBENCH_OFFLINE=1
```

将使用本地规则模板生成 creative/script/storyboard，HyperFrames 渲染链路仍可验收。

联网生产时请移除此项，使用真实 OpenAI 生成。

## API

- `POST /api/jobs` 创建任务
- `GET /api/jobs/:jobId` 查询进度
- `POST /api/jobs/:jobId/cancel` 取消
- `POST /api/jobs/:jobId/retry` 重试
- `GET /api/config` 密钥与依赖状态（不暴露 key 值）

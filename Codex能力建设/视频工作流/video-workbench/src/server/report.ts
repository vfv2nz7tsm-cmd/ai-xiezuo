import path from "node:path";
import type { CreativeBrief, JobRecord, Storyboard } from "../shared/types.js";
import { escapeHtml, readText, writeText } from "./utils.js";

function keyStatus(name: string): string {
  const val = process.env[name]?.trim();
  return val ? "已配置" : "未配置";
}

export async function generateReport(
  job: JobRecord,
  creative: CreativeBrief,
  script: string,
  storyboard: Storyboard,
  probeSummary?: string,
): Promise<string> {
  const jobDir = path.join(
    process.env.OUTPUT_ROOT || path.resolve(process.cwd(), "jobs"),
    job.jobId,
  );

  const promptsNote = (await readText(path.join(jobDir, "prompts", "hyperframes_notes.md"))) || "";

  const sceneRows = storyboard.scenes
    .map(
      (s) =>
        `<tr><td>${escapeHtml(s.id)}</td><td>${s.start}s</td><td>${s.duration}s</td><td>${escapeHtml(s.visual)}</td><td>${escapeHtml(s.caption)}</td></tr>`,
    )
    .join("\n");

  const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>视频生成报告 · ${escapeHtml(job.jobId)}</title>
  <style>
    :root { --ink:#172026; --muted:#65717d; --line:#d9e1e8; --paper:#f8fafb; --blue:#1c6dd0; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; color:var(--ink); background:var(--paper); line-height:1.55; }
    .wrap { max-width:1080px; margin:0 auto; padding:32px 24px 64px; }
    h1 { margin:0 0 8px; font-size:28px; }
    h2 { margin:32px 0 12px; font-size:18px; border-bottom:1px solid var(--line); padding-bottom:8px; }
    .meta { color:var(--muted); font-size:14px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; }
    .card { background:#fff; border:1px solid var(--line); border-radius:8px; padding:14px; }
    .card strong { display:block; font-size:12px; color:var(--muted); margin-bottom:4px; }
    pre, .script { background:#fff; border:1px solid var(--line); border-radius:8px; padding:16px; white-space:pre-wrap; font-size:14px; }
    table { width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); border-radius:8px; overflow:hidden; }
    th, td { border-bottom:1px solid var(--line); padding:10px 12px; text-align:left; font-size:14px; vertical-align:top; }
    th { background:#eef4f7; font-weight:600; }
    video { width:100%; max-width:360px; border-radius:8px; background:#000; }
    a { color:var(--blue); }
    .ok { color:#138a5b; } .no { color:#b84444; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>视频生成报告</h1>
    <p class="meta">Job ${escapeHtml(job.jobId)} · ${escapeHtml(job.createdAt)} · 状态 ${escapeHtml(job.status)}</p>

    <h2>输入摘要</h2>
    <div class="grid">
      <div class="card"><strong>输入类型</strong>${escapeHtml(job.input.inputType)}</div>
      <div class="card"><strong>平台 / 画幅</strong>${escapeHtml(job.input.platform)} · ${escapeHtml(job.input.aspectRatio)}</div>
      <div class="card"><strong>时长</strong>${job.input.durationSec} 秒</div>
      <div class="card"><strong>风格</strong>${escapeHtml(job.input.style)}</div>
      <div class="card"><strong>模式</strong>${escapeHtml(job.input.mode)}</div>
    </div>
    <pre>${escapeHtml(job.input.text.slice(0, 2000))}</pre>

    <h2>创意 Brief</h2>
    <pre>${escapeHtml(JSON.stringify(creative, null, 2))}</pre>

    <h2>脚本</h2>
    <div class="script">${escapeHtml(script)}</div>

    <h2>分镜</h2>
    <table>
      <thead><tr><th>场景</th><th>开始</th><th>时长</th><th>画面</th><th>字幕</th></tr></thead>
      <tbody>${sceneRows}</tbody>
    </table>

    <h2>提示词备注</h2>
    <pre>${escapeHtml(promptsNote)}</pre>

    <h2>渲染产物</h2>
    <div class="grid">
      <div class="card"><strong>预览</strong><a href="renders/preview.mp4">preview.mp4</a></div>
      <div class="card"><strong>成片</strong><a href="renders/final.mp4">final.mp4</a></div>
      <div class="card"><strong>HyperFrames</strong><a href="hyperframes/index.html">index.html</a></div>
    </div>
    ${probeSummary ? `<pre>${escapeHtml(probeSummary)}</pre>` : ""}

    <h2>密钥配置（仅变量名）</h2>
    <table>
      <thead><tr><th>变量</th><th>状态</th></tr></thead>
      <tbody>
        <tr><td>OPENAI_API_KEY</td><td class="${process.env.OPENAI_API_KEY ? "ok" : "no"}">${keyStatus("OPENAI_API_KEY")}</td></tr>
        <tr><td>MUAPI_KEY</td><td class="${process.env.MUAPI_KEY ? "ok" : "no"}">${keyStatus("MUAPI_KEY")}</td></tr>
        <tr><td>ELEVENLABS_API_KEY</td><td class="${process.env.ELEVENLABS_API_KEY ? "ok" : "no"}">${keyStatus("ELEVENLABS_API_KEY")}</td></tr>
        <tr><td>VOLCENGINE_API_KEY</td><td class="${process.env.VOLCENGINE_API_KEY ? "ok" : "no"}">${keyStatus("VOLCENGINE_API_KEY")}</td></tr>
      </tbody>
    </table>
  </div>
</body>
</html>`;

  const reportPath = path.join(jobDir, "report.html");
  await writeText(reportPath, html);
  return reportPath;
}

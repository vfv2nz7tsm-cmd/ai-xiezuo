import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import type { JobInput, Storyboard } from "../../shared/types.js";
import {
  ensureDir,
  runCommand,
  summarizeLog,
  writeText,
} from "../utils.js";

const projectRoot = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "../../..",
);

function hyperframesBin(): string {
  const local = path.join(projectRoot, "node_modules", ".bin", "hyperframes");
  return local;
}

async function runHyperframes(
  args: string[],
  cwd?: string,
): Promise<Awaited<ReturnType<typeof runCommand>>> {
  const bin = hyperframesBin();
  try {
    await fs.access(bin);
    return runCommand(bin, args, { cwd });
  } catch {
    return runCommand("npx", ["--yes", "hyperframes", ...args], { cwd });
  }
}

interface Palette {
  bg: string[];
  text: string;
  accent: string;
  title: string;
}

const PALETTES: Record<JobInput["style"], Palette> = {
  inspirational: {
    bg: ["#1a1a2e", "#16213e", "#0f3460"],
    text: "#ffffff",
    accent: "#e85d04",
    title: "#ffd166",
  },
  family: {
    bg: ["#2d6a4f", "#40916c", "#52b788"],
    text: "#ffffff",
    accent: "#ffd6a5",
    title: "#d8f3dc",
  },
  professional: {
    bg: ["#172026", "#1c2a35", "#243442"],
    text: "#f8fafb",
    accent: "#1c6dd0",
    title: "#7eb8ff",
  },
  documentary: {
    bg: ["#3d3a36", "#5c574f", "#6b5b4a"],
    text: "#f5f0e8",
    accent: "#c9a96e",
    title: "#ffffff",
  },
  lively: {
    bg: ["#ff6b6b", "#4ecdc4", "#ffe66d"],
    text: "#172026",
    accent: "#ffffff",
    title: "#172026",
  },
};

function dimensions(aspectRatio: string): { width: number; height: number } {
  switch (aspectRatio) {
    case "16:9":
      return { width: 1920, height: 1080 };
    case "3:4":
      return { width: 1080, height: 1440 };
    case "1:1":
      return { width: 1080, height: 1080 };
    default:
      return { width: 1080, height: 1920 };
  }
}

function escapeAttr(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/"/g, "&quot;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function wrapCaption(text: string, max = 14): string {
  const lines: string[] = [];
  let line = "";
  for (const ch of text) {
    if (line.length >= max) {
      lines.push(line);
      line = "";
    }
    line += ch;
  }
  if (line) lines.push(line);
  return lines.join("<br/>");
}

export function buildIndexHtml(
  jobId: string,
  input: JobInput,
  storyboard: Storyboard,
  sceneImages: Record<string, string> = {},
): string {
  const { width, height } = dimensions(storyboard.meta.aspectRatio);
  const palette = PALETTES[input.style];
  const compositionId = `video-${jobId.replace(/[^a-zA-Z0-9_-]/g, "-")}`;
  const totalDuration = storyboard.meta.durationSec;
  const captionFontSize = width > height ? 44 : 52;

  const sceneClips = storyboard.scenes
    .map((scene, i) => {
      const bg = palette.bg[i % palette.bg.length];
      const img = sceneImages[scene.id];
      const captionHtml = wrapCaption(scene.caption || scene.voiceover);
      const bgEl = img
        ? `
  <div id="${scene.id}-bg" class="clip scene-bg"
       data-start="${scene.start}" data-duration="${scene.duration}" data-track-index="0"
       style="position:absolute;inset:0;overflow:hidden;background:#000;">
    <img id="${scene.id}-img" src="${img}" alt=""
         style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;" />
  </div>`
        : `
  <div id="${scene.id}-bg" class="clip scene-bg"
       data-start="${scene.start}" data-duration="${scene.duration}" data-track-index="0"
       style="position:absolute;inset:0;background:${bg};"></div>`;
      return `${bgEl}
  <div id="${scene.id}-shade" class="clip scene-shade"
       data-start="${scene.start}" data-duration="${scene.duration}" data-track-index="1"
       style="position:absolute;left:0;right:0;bottom:0;height:34%;background:linear-gradient(to top, rgba(0,0,0,0.72), rgba(0,0,0,0));"></div>
  <p id="${scene.id}-caption" class="clip scene-caption"
     data-start="${scene.start}" data-duration="${scene.duration}" data-track-index="2"
     style="position:absolute;bottom:7%;left:6%;right:6%;margin:0;font-size:${captionFontSize}px;font-weight:700;color:#ffffff;line-height:1.4;text-align:center;text-shadow:0 2px 12px rgba(0,0,0,0.6);">
    ${captionHtml}
  </p>`;
    })
    .join("\n");

  const animBlocks = storyboard.scenes
    .map((scene, i) => {
      const t = scene.start;
      const d = scene.duration;
      const fadeOut = Math.max(0.4, Math.min(0.8, d * 0.15));
      const img = sceneImages[scene.id];
      // Ken Burns：奇偶场景交替推近/拉远 + 轻微平移，让静态图有镜头感
      const zoomIn = i % 2 === 0;
      const kenBurns = img
        ? `
    tl.fromTo("#${scene.id}-img",
      { scale: ${zoomIn ? 1.0 : 1.14}, xPercent: ${zoomIn ? -1.5 : 1.5} },
      { scale: ${zoomIn ? 1.14 : 1.0}, xPercent: ${zoomIn ? 1.5 : -1.5}, duration: ${d}, ease: "none" }, ${t});`
        : "";
      return `
    tl.from("#${scene.id}-bg", { opacity: 0, duration: 0.45 }, ${t});${kenBurns}
    tl.from("#${scene.id}-shade", { opacity: 0, duration: 0.45 }, ${t});
    tl.from("#${scene.id}-caption", { opacity: 0, y: 30, duration: 0.5 }, ${t + 0.2});
    tl.to(["#${scene.id}-bg", "#${scene.id}-shade", "#${scene.id}-caption"],
      { opacity: 0, duration: ${fadeOut} }, ${t + d - fadeOut});
    tl.set(["#${scene.id}-bg", "#${scene.id}-shade", "#${scene.id}-caption"],
      { opacity: 0 }, ${t + d});`;
    })
    .join("\n");

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=${width}, height=${height}" />
  <title>${compositionId}</title>
  <style>
    * { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; background: #000; overflow: hidden; }
    #root {
      position: relative;
      width: ${width}px;
      height: ${height}px;
      overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
    }
    .scene-bg, .accent-bar, .scene-title, .scene-caption { will-change: opacity, transform; }
  </style>
</head>
<body>
<div id="root" data-composition-id="${compositionId}"
     data-start="0" data-width="${width}" data-height="${height}">
${sceneClips}
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script>
  const tl = gsap.timeline({ paused: true });
${animBlocks}
  window.__timelines = window.__timelines || {};
  window.__timelines["${compositionId}"] = tl;
</script>
</body>
</html>`;
}

export async function initHyperframesProject(hfDir: string): Promise<void> {
  await ensureDir(hfDir);

  const result = await runHyperframes([
    "init",
    hfDir,
    "--non-interactive",
    "--example",
    "blank",
  ]);

  if (result.code !== 0) {
    await ensureDir(path.join(hfDir, "assets"));
    await ensureDir(path.join(hfDir, "compositions"));
    await writeText(
      path.join(hfDir, "meta.json"),
      JSON.stringify({ name: path.basename(hfDir), scaffold: "manual" }, null, 2),
    );
  }
}

export async function writeHyperframesProject(
  jobId: string,
  jobDir: string,
  input: JobInput,
  storyboard: Storyboard,
): Promise<string> {
  const hfDir = path.join(jobDir, "hyperframes");
  await initHyperframesProject(hfDir);

  // 把 assets 阶段生成的场景图复制进工程，index.html 内用相对路径引用
  const sceneImages: Record<string, string> = {};
  const imageResults = await readJsonFile<Array<{ sceneId: string; relPath: string | null }>>(
    path.join(jobDir, "assets", "scene_images.json"),
  );
  if (imageResults) {
    await ensureDir(path.join(hfDir, "assets"));
    for (const item of imageResults) {
      if (!item.relPath) continue;
      const src = path.join(jobDir, item.relPath);
      const destRel = `assets/${item.sceneId}.png`;
      try {
        await fs.copyFile(src, path.join(hfDir, destRel));
        sceneImages[item.sceneId] = destRel;
      } catch {
        /* 图片缺失则该场景降级为色块 */
      }
    }
  }

  const designMd = [
    "# DESIGN",
    "",
    `- Job: ${jobId}`,
    `- Aspect: ${storyboard.meta.aspectRatio}`,
    `- Duration: ${storyboard.meta.durationSec}s`,
    `- Style: ${input.style}`,
    `- Scenes: ${storyboard.scenes.length}`,
    `- Scene images: ${Object.keys(sceneImages).length}`,
    "",
    Object.keys(sceneImages).length
      ? "AI 场景图背景 + Ken Burns 镜头动效 + 底部字幕条。"
      : "纯文字 + 色块 + GSAP 动效，无外部图片依赖。",
  ].join("\n");

  await writeText(path.join(hfDir, "DESIGN.md"), designMd);
  await writeText(
    path.join(hfDir, "index.html"),
    buildIndexHtml(jobId, input, storyboard, sceneImages),
  );

  return "hyperframes/";
}

async function readJsonFile<T>(filePath: string): Promise<T | null> {
  try {
    return JSON.parse(await fs.readFile(filePath, "utf8")) as T;
  } catch {
    return null;
  }
}

export async function lintHyperframes(hfDir: string): Promise<string> {
  const result = await runHyperframes(["lint", "--json"], hfDir);

  await fs.writeFile(path.join(hfDir, "..", "lint.json"), result.stdout || result.stderr, "utf8");

  if (result.code !== 0) {
    throw new Error(`HyperFrames lint 失败:\n${summarizeLog(result.stderr || result.stdout, 800)}`);
  }

  return summarizeLog(result.stdout || "lint 通过", 300);
}

export async function inspectHyperframes(hfDir: string): Promise<string> {
  const result = await runHyperframes(["inspect", "--json"], hfDir);
  const output = result.stdout || result.stderr;
  await fs.writeFile(path.join(hfDir, "..", "inspect.json"), output, "utf8");

  if (result.code !== 0) {
    let parsed: { ok?: boolean; error?: string } = {};
    try {
      parsed = JSON.parse(output) as { ok?: boolean; error?: string };
    } catch {
      /* ignore */
    }
    return `inspect 跳过（非阻塞）: ${parsed.error || summarizeLog(output, 200)}`;
  }

  return summarizeLog(output || "inspect 通过", 300);
}

export async function renderHyperframes(
  hfDir: string,
  outputPath: string,
  quality: "draft" | "high",
): Promise<string> {
  await ensureDir(path.dirname(outputPath));

  const result = await runHyperframes(
    ["render", "--quality", quality, "--output", outputPath],
    hfDir,
  );

  if (result.code !== 0) {
    throw new Error(
      `HyperFrames render (${quality}) 失败:\n${summarizeLog(result.stderr || result.stdout, 800)}`,
    );
  }

  return summarizeLog(result.stdout || `已渲染 ${quality}`, 300);
}

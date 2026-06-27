import fs from "node:fs/promises";
import path from "node:path";
import type { JobInput, Storyboard, Style } from "../../shared/types.js";
import { ensureDir, writeJson } from "../utils.js";

const IMAGE_MODEL = process.env.OPENAI_IMAGE_MODEL?.trim() || "gpt-image-2";
const CONCURRENCY = 3;

const STYLE_PROMPTS: Record<Style, string> = {
  inspirational: "热血励志氛围，强对比戏剧光影，电影感",
  family: "温暖亲子氛围，柔和夏日阳光，写实摄影",
  professional: "专业体育机构质感，干净构图，商业摄影",
  documentary: "纪实摄影风格，自然光，真实抓拍感",
  lively: "明亮活泼色彩，高饱和，轻松愉快氛围",
};

function imageSize(aspectRatio: string): string {
  switch (aspectRatio) {
    case "16:9":
      return "1536x1024";
    case "1:1":
      return "1024x1024";
    default:
      // 9:16 / 3:4 都用竖图，渲染时 cover 裁切
      return "1024x1536";
  }
}

function buildImagePrompt(visual: string, input: JobInput): string {
  return [
    visual,
    STYLE_PROMPTS[input.style],
    "中国青少年篮球培训场景",
    "画面中不要出现任何文字、水印、logo",
  ].join("，");
}

interface ImageApiResponse {
  data?: Array<{ url?: string; b64_json?: string }>;
  error?: { message?: string };
}

async function generateOneImage(
  prompt: string,
  size: string,
  destPath: string,
): Promise<void> {
  const apiKey = process.env.OPENAI_API_KEY?.trim();
  if (!apiKey) throw new Error("缺少 OPENAI_API_KEY");
  const baseUrl = (process.env.OPENAI_BASE_URL || "https://api.openai.com/v1").replace(/\/$/, "");

  const res = await fetch(`${baseUrl}/images/generations`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ model: IMAGE_MODEL, prompt, size, n: 1 }),
  });

  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`图片 API 错误 (${res.status}): ${errText.slice(0, 200)}`);
  }

  const data = (await res.json()) as ImageApiResponse;
  const item = data.data?.[0];
  if (!item) throw new Error(data.error?.message || "图片 API 返回空数据");

  let buf: Buffer;
  if (item.b64_json) {
    buf = Buffer.from(item.b64_json, "base64");
  } else if (item.url) {
    const imgRes = await fetch(item.url);
    if (!imgRes.ok) throw new Error(`图片下载失败 (${imgRes.status})`);
    buf = Buffer.from(await imgRes.arrayBuffer());
  } else {
    throw new Error("图片 API 既无 b64 也无 url");
  }

  await ensureDir(path.dirname(destPath));
  await fs.writeFile(destPath, buf);
}

export interface SceneImageResult {
  sceneId: string;
  /** 相对 jobDir 的路径，失败为 null（渲染端降级为色块背景） */
  relPath: string | null;
  error?: string;
}

export async function generateSceneImages(
  jobDir: string,
  input: JobInput,
  storyboard: Storyboard,
  onProgress?: (done: number, total: number) => void,
): Promise<SceneImageResult[]> {
  const scenes = storyboard.scenes;
  const size = imageSize(storyboard.meta.aspectRatio);
  const results: SceneImageResult[] = scenes.map((s) => ({ sceneId: s.id, relPath: null }));
  let done = 0;
  let cursor = 0;

  async function worker(): Promise<void> {
    while (cursor < scenes.length) {
      const idx = cursor++;
      const scene = scenes[idx];
      const relPath = `assets/scenes/${scene.id}.png`;
      const prompt = buildImagePrompt(scene.visual, input);
      // 失败重试一次，再失败就降级，不阻塞整个任务
      for (let attempt = 0; attempt < 2; attempt++) {
        try {
          await generateOneImage(prompt, size, path.join(jobDir, relPath));
          results[idx] = { sceneId: scene.id, relPath };
          break;
        } catch (err) {
          const message = err instanceof Error ? err.message : String(err);
          results[idx] = { sceneId: scene.id, relPath: null, error: message };
        }
      }
      done++;
      onProgress?.(done, scenes.length);
    }
  }

  await Promise.all(
    Array.from({ length: Math.min(CONCURRENCY, scenes.length) }, () => worker()),
  );

  await writeJson(path.join(jobDir, "assets", "scene_images.json"), results);
  return results;
}

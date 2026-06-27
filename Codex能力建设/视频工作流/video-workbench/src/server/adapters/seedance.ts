import type { Storyboard, StoryboardScene } from "../../shared/types.js";
import { ensureDir, writeText } from "../utils.js";
import path from "node:path";

function buildSeedancePrompt(scene: StoryboardScene, index: number): string {
  return [
    `# Scene ${index + 1} (${scene.id})`,
    "",
    "## Scene",
    scene.visual,
    "",
    "## Subject",
    scene.caption || scene.voiceover,
    "",
    "## Action",
    scene.motion,
    "",
    "## Camera",
    "Smooth cinematic push-in, stable framing for mobile vertical viewing",
    "",
    "## Audio",
    scene.voiceover,
    "",
    "## Pacing / Style",
    "Professional sports education brand, readable typography, confident pacing",
    "",
    "## Avoid",
    "No watermark, no distorted faces, no unreadable small text, no shaky handheld",
  ].join("\n");
}

export async function generatePrompts(
  jobDir: string,
  storyboard: Storyboard,
): Promise<string> {
  const promptsDir = path.join(jobDir, "prompts");
  await ensureDir(promptsDir);

  const notes: string[] = [
    "# HyperFrames 制作备注",
    "",
    "本地动效模式：以下 Seedance 提示词供 V0.2 AI 素材增强使用。",
    "当前版本使用纯文字/色块/GSAP 动效渲染。",
    "",
  ];

  for (let i = 0; i < storyboard.scenes.length; i++) {
    const scene = storyboard.scenes[i];
    const filename = `seedance_${scene.id}.txt`;
    const content = buildSeedancePrompt(scene, i);
    await writeText(path.join(promptsDir, filename), content);
    notes.push(`- ${filename}: ${scene.visual.slice(0, 60)}`);
  }

  const notesPath = path.join(promptsDir, "hyperframes_notes.md");
  await writeText(notesPath, notes.join("\n"));
  return "prompts/";
}

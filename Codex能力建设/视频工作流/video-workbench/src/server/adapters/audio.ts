import fs from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import type { JobInput, Storyboard, Style } from "../../shared/types.js";
import { ensureDir, runCommand } from "../utils.js";

const projectRoot = path.resolve(
  path.dirname(new URL(import.meta.url).pathname),
  "../../..",
);

// edge-tts 由 pipx 装在 ~/.local/bin，dev server 的 PATH 不一定包含
async function edgeTtsBin(): Promise<string> {
  const candidates = [
    path.join(os.homedir(), ".local", "bin", "edge-tts"),
    "/opt/homebrew/bin/edge-tts",
    "edge-tts",
  ];
  for (const bin of candidates) {
    try {
      if (bin.includes("/")) await fs.access(bin);
      return bin;
    } catch {
      /* try next */
    }
  }
  return "edge-tts";
}

const VOICE_BY_STYLE: Record<Style, string> = {
  inspirational: "zh-CN-YunjianNeural", // 激昂解说男声
  family: "zh-CN-XiaoxiaoNeural", // 温暖女声
  professional: "zh-CN-YunjianNeural",
  documentary: "zh-CN-YunyangNeural", // 新闻播报男声
  lively: "zh-CN-XiaoyiNeural", // 活泼女声
};

async function probeDuration(filePath: string): Promise<number> {
  const result = await runCommand("ffprobe", [
    "-v", "error",
    "-show_entries", "format=duration",
    "-of", "csv=p=0",
    filePath,
  ]);
  const dur = Number(result.stdout.trim());
  return Number.isFinite(dur) ? dur : 0;
}

interface VoiceClip {
  filePath: string;
  startSec: number;
}

async function generateVoiceClips(
  jobDir: string,
  input: JobInput,
  storyboard: Storyboard,
): Promise<VoiceClip[]> {
  const audioDir = path.join(jobDir, "audio");
  await ensureDir(audioDir);
  const bin = await edgeTtsBin();
  const voice = process.env.TTS_VOICE?.trim() || VOICE_BY_STYLE[input.style];
  const clips: VoiceClip[] = [];

  for (const scene of storyboard.scenes) {
    const text = scene.voiceover?.trim();
    if (!text) continue;
    const rawPath = path.join(audioDir, `voice_${scene.id}_raw.mp3`);
    const result = await runCommand(bin, [
      "--voice", voice,
      "--text", text,
      "--write-media", rawPath,
    ]);
    if (result.code !== 0) {
      throw new Error(`edge-tts 失败 (${scene.id}): ${result.stderr.slice(0, 200)}`);
    }

    // 配音比场景长就加速（上限 1.35x），避免叠到下一场景
    let finalPath = rawPath;
    const dur = await probeDuration(rawPath);
    if (dur > scene.duration && scene.duration > 0) {
      const tempo = Math.min(dur / scene.duration, 1.35);
      const fitPath = path.join(audioDir, `voice_${scene.id}.mp3`);
      const ff = await runCommand("ffmpeg", [
        "-y", "-i", rawPath,
        "-filter:a", `atempo=${tempo.toFixed(3)}`,
        fitPath,
      ]);
      if (ff.code === 0) finalPath = fitPath;
    }
    clips.push({ filePath: finalPath, startSec: scene.start });
  }
  return clips;
}

async function findBgm(): Promise<string | null> {
  const bgmDir = path.join(projectRoot, "assets", "bgm");
  try {
    const files = (await fs.readdir(bgmDir)).filter((f) =>
      /\.(mp3|m4a|wav|aac|flac)$/i.test(f),
    );
    if (!files.length) return null;
    return path.join(bgmDir, files[0]);
  } catch {
    return null;
  }
}

/**
 * 给无声成片混入配音 + BGM，原地替换 videoPaths 中每个文件。
 * TTS 只生成一遍，preview/final 复用同一批配音。
 * 返回描述日志；任何一步失败抛错由调用方决定降级。
 */
export async function addAudioTrack(
  jobDir: string,
  input: JobInput,
  storyboard: Storyboard,
  videoPaths: string | string[],
): Promise<string> {
  const targets = Array.isArray(videoPaths) ? videoPaths : [videoPaths];
  const totalDur = storyboard.meta.durationSec;
  const clips = await generateVoiceClips(jobDir, input, storyboard);
  const bgm = await findBgm();

  if (!clips.length && !bgm) {
    return "无配音文本且未放置 BGM（assets/bgm/），保持无声";
  }

  for (const videoPath of targets) {
    const args: string[] = ["-y", "-i", videoPath];
    const filters: string[] = [];
    const mixInputs: string[] = [];

    clips.forEach((clip, i) => {
      args.push("-i", clip.filePath);
      const delayMs = Math.round(clip.startSec * 1000);
      filters.push(`[${i + 1}:a]adelay=${delayMs}|${delayMs},apad[v${i}]`);
      mixInputs.push(`[v${i}]`);
    });

    if (bgm) {
      args.push("-stream_loop", "-1", "-i", bgm);
      const bgmIdx = clips.length + 1;
      const fadeStart = Math.max(0, totalDur - 2).toFixed(1);
      filters.push(
        `[${bgmIdx}:a]atrim=0:${totalDur},volume=0.16,afade=t=out:st=${fadeStart}:d=2[bg]`,
      );
      mixInputs.push("[bg]");
    }

    filters.push(
      `${mixInputs.join("")}amix=inputs=${mixInputs.length}:normalize=0[mix]`,
    );

    const outPath = videoPath.replace(/\.mp4$/, "_audio.mp4");
    args.push(
      "-filter_complex", filters.join(";"),
      "-map", "0:v", "-map", "[mix]",
      "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
      "-ar", "44100", "-ac", "2",
      "-t", String(totalDur),
      outPath,
    );

    const result = await runCommand("ffmpeg", args);
    if (result.code !== 0) {
      throw new Error(`音频混流失败: ${result.stderr.slice(-300)}`);
    }
    await fs.rename(outPath, videoPath);
  }

  return `配音 ${clips.length} 段${bgm ? ` + BGM(${path.basename(bgm)})` : "（无 BGM，可放入 assets/bgm/）"}`;
}

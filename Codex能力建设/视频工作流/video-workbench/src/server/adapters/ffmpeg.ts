import { runCommand } from "../utils.js";

export interface ProbeResult {
  duration: number | null;
  width: number | null;
  height: number | null;
  raw: Record<string, unknown>;
}

export async function probeVideo(filePath: string): Promise<ProbeResult> {
  const result = await runCommand("ffprobe", [
    "-v",
    "error",
    "-show_entries",
    "format=duration:stream=width,height",
    "-of",
    "json",
    filePath,
  ]);

  if (result.code !== 0) {
    throw new Error(`ffprobe 失败: ${result.stderr || result.stdout}`);
  }

  const raw = JSON.parse(result.stdout) as {
    format?: { duration?: string };
    streams?: Array<{ width?: number; height?: number }>;
  };

  const videoStream = raw.streams?.find((s) => s.width && s.height);

  return {
    duration: raw.format?.duration ? Number(raw.format.duration) : null,
    width: videoStream?.width ?? null,
    height: videoStream?.height ?? null,
    raw: raw as Record<string, unknown>,
  };
}

export async function checkFfmpeg(): Promise<boolean> {
  try {
    const result = await runCommand("ffmpeg", ["-version"]);
    return result.code === 0;
  } catch {
    return false;
  }
}

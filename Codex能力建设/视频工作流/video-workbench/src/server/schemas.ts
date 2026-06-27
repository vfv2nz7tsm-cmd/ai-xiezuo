import type {
  InputType,
  JobInput,
  Mode,
  Platform,
  Style,
} from "../shared/types.js";

const INPUT_TYPES: InputType[] = [
  "article",
  "idea",
  "talking_head",
  "column",
  "ai_drama",
];

const PLATFORMS: Platform[] = [
  "douyin",
  "channels",
  "bilibili",
  "xiaohongshu",
  "square",
];

const STYLES: Style[] = [
  "inspirational",
  "family",
  "professional",
  "documentary",
  "lively",
];

const MODES: Mode[] = [
  "ai_image",
  "local_motion",
  "ai_enhanced",
  "live_edit",
  "batch_column",
];

const ASPECT_BY_PLATFORM: Record<Platform, string> = {
  douyin: "9:16",
  channels: "9:16",
  bilibili: "16:9",
  xiaohongshu: "3:4",
  square: "1:1",
};

export function normalizeJobInput(body: Record<string, unknown>): JobInput {
  const inputType = INPUT_TYPES.includes(body.inputType as InputType)
    ? (body.inputType as InputType)
    : "article";

  const platform = PLATFORMS.includes(body.platform as Platform)
    ? (body.platform as Platform)
    : "douyin";

  const style = STYLES.includes(body.style as Style)
    ? (body.style as Style)
    : "professional";

  const mode = MODES.includes(body.mode as Mode)
    ? (body.mode as Mode)
    : "ai_image";

  const text = typeof body.text === "string" ? body.text.trim() : "";
  // multipart 表单里数字以字符串到达，必须先转型
  const durationNum = Number(body.durationSec);
  const durationSec =
    Number.isFinite(durationNum) && durationNum > 0 ? durationNum : 30;

  const aspectRatio =
    typeof body.aspectRatio === "string" && body.aspectRatio
      ? body.aspectRatio
      : ASPECT_BY_PLATFORM[platform];

  const assets = Array.isArray(body.assets)
    ? body.assets.filter((a): a is string => typeof a === "string")
    : [];

  return {
    inputType,
    text,
    platform,
    aspectRatio,
    durationSec,
    style,
    mode,
    assets,
  };
}

export function validateJobInput(input: JobInput): string | null {
  if (!input.text && input.assets.length === 0) {
    return "请提供文本内容或上传素材";
  }
  if (input.mode === "ai_image" && !process.env.OPENAI_API_KEY?.trim()) {
    return "AI 图片画报模式需要配置 OPENAI_API_KEY";
  }
  if (input.mode === "live_edit" && input.assets.length === 0) {
    return "真人剪辑模式需要上传视频素材";
  }
  if (input.mode === "ai_enhanced" && !process.env.MUAPI_KEY) {
    return "AI 素材增强模式需要配置 MUAPI_KEY（当前未配置，请改用「本地动效 MP4」）";
  }
  return null;
}

export const PIPELINE_STAGES = [
  "queued",
  "creative",
  "script",
  "storyboard",
  "prompts",
  "assets",
  "composition",
  "validate",
  "render",
  "package",
  "done",
] as const;

export const SCRIPT_ONLY_STAGES = [
  "queued",
  "creative",
  "script",
  "storyboard",
  "prompts",
  "done",
] as const;

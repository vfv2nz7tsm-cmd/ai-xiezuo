export type InputType =
  | "article"
  | "idea"
  | "talking_head"
  | "column"
  | "ai_drama";

export type Platform =
  | "douyin"
  | "channels"
  | "bilibili"
  | "xiaohongshu"
  | "square";

export type Style =
  | "inspirational"
  | "family"
  | "professional"
  | "documentary"
  | "lively";

export type Mode =
  | "ai_image"
  | "local_motion"
  | "ai_enhanced"
  | "live_edit"
  | "batch_column";

export type StageName =
  | "queued"
  | "creative"
  | "script"
  | "storyboard"
  | "prompts"
  | "assets"
  | "composition"
  | "validate"
  | "render"
  | "package"
  | "done";

export type StageStatus = "pending" | "running" | "done" | "failed" | "skipped";

export interface JobInput {
  inputType: InputType;
  text: string;
  platform: Platform;
  aspectRatio: string;
  durationSec: number;
  style: Style;
  mode: Mode;
  assets: string[];
}

export interface StageInfo {
  name: StageName;
  status: StageStatus;
  artifact?: string;
  log?: string;
  error?: string;
  startedAt?: string;
  finishedAt?: string;
}

export interface JobArtifacts {
  script?: string | null;
  storyboard?: string | null;
  creative?: string | null;
  preview?: string | null;
  final?: string | null;
  report?: string | null;
  hyperframes?: string | null;
}

export interface JobRecord {
  jobId: string;
  status: StageName;
  input: JobInput;
  stages: StageInfo[];
  artifacts: JobArtifacts;
  createdAt: string;
  updatedAt: string;
  cancelled?: boolean;
  error?: string;
}

export interface CreativeBrief {
  objective: string;
  audience: string;
  promise: string;
  hook: string;
  tone: string;
  visual_direction: string;
  audio_direction: string;
  cta: string;
  risks: string[];
}

export interface StoryboardScene {
  id: string;
  start: number;
  duration: number;
  visual: string;
  voiceover: string;
  caption: string;
  motion: string;
  assetNeed: "text" | "image" | "video" | "generated";
}

export interface Storyboard {
  meta: {
    durationSec: number;
    aspectRatio: string;
    fps: number;
  };
  scenes: StoryboardScene[];
}

export interface EnvConfig {
  openai: boolean;
  muapi: boolean;
  elevenlabs: boolean;
  volcengine: boolean;
  outputRoot: string;
  ffmpeg: boolean;
  nodeVersion: string;
}

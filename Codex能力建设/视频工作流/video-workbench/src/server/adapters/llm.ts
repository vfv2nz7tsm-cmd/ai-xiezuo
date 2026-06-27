import type { CreativeBrief, JobInput, Storyboard } from "../../shared/types.js";

function useOffline(): boolean {
  return process.env.VIDEO_WORKBENCH_OFFLINE === "1";
}

function openAiBaseUrl(): string {
  return (process.env.OPENAI_BASE_URL || "https://api.openai.com/v1").replace(/\/$/, "");
}

const CREATIVE_SYSTEM = `你是视频生产策划。把用户输入拆成可执行视频 brief。
必须输出 JSON，不要输出解释。
字段：objective, audience, promise, hook, tone, visual_direction, audio_direction, cta, risks（字符串数组）。`;

function requireOpenAI(): { apiKey: string; model: string } {
  const apiKey = process.env.OPENAI_API_KEY?.trim();
  if (!apiKey) {
    throw new Error("缺少 OPENAI_API_KEY，不能生成脚本分镜");
  }
  return {
    apiKey,
    model: process.env.OPENAI_MODEL?.trim() || "gpt-5.5",
  };
}

// 中转（api.yuanshancrm.asia）的 chat/completions 兼容层返回空 choices，
// 只有 /v1/responses 能正常出文本，故统一走 responses API。
async function chat(
  system: string,
  user: string,
  jsonMode = false,
): Promise<string> {
  const { apiKey, model } = requireOpenAI();

  const body: Record<string, unknown> = {
    model,
    stream: false,
    input: [
      { role: "system", content: system },
      { role: "user", content: user },
    ],
  };

  if (jsonMode) {
    body.text = { format: { type: "json_object" } };
  }

  let res: Response;
  try {
    res = await fetch(`${openAiBaseUrl()}/responses`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
    });
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    throw new Error(`OpenAI 网络请求失败: ${msg}`);
  }

  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`OpenAI API 错误 (${res.status}): ${errText.slice(0, 300)}`);
  }

  const data = (await res.json()) as {
    output?: Array<{
      type?: string;
      content?: Array<{ type?: string; text?: string }>;
    }>;
  };

  const message = data.output?.find((item) => item.type === "message");
  const content = message?.content
    ?.map((part) => part.text || "")
    .join("")
    .trim();
  if (!content) {
    throw new Error("OpenAI 返回空内容");
  }
  return content;
}

function parseJson<T>(raw: string): T {
  const cleaned = raw.replace(/^```json\s*/i, "").replace(/```\s*$/i, "").trim();
  return JSON.parse(cleaned) as T;
}

function styleLabel(style: JobInput["style"]): string {
  const map: Record<JobInput["style"], string> = {
    inspirational: "热血励志",
    family: "温情亲子",
    professional: "专业权威",
    documentary: "纪录片真实",
    lively: "轻松活泼",
  };
  return map[style];
}

function generateCreativeLocal(input: JobInput): CreativeBrief {
  const snippet = input.text.slice(0, 80);
  return {
    objective: `在 ${input.durationSec} 秒内传达核心信息并引导行动`,
    audience: "本地家长与青少年目标用户",
    promise: snippet || "清晰展示活动价值",
    hook: snippet.slice(0, 18) || "开场强钩子",
    tone: styleLabel(input.style),
    visual_direction: "大字标题 + 色块背景 + 逐场景字幕",
    audio_direction: "轻快节奏，无口播也可独立观看",
    cta: "立即预约 / 了解更多",
    risks: ["离线模板生成，建议联网后重新生成以获得更佳文案"],
  };
}

function splitSentences(text: string): string[] {
  return text
    .split(/[。！？\n]/)
    .map((s) => s.trim())
    .filter(Boolean);
}

function generateScriptLocal(input: JobInput, creative: CreativeBrief): string {
  const sentences = splitSentences(input.text);
  const sceneCount = Math.max(3, Math.min(6, Math.ceil(input.durationSec / 6)));
  const chunk = Math.max(1, Math.ceil(sentences.length / sceneCount));
  const lines: string[] = ["# 视频脚本（离线模板）", ""];

  for (let i = 0; i < sceneCount; i++) {
    const part = sentences.slice(i * chunk, (i + 1) * chunk).join("。") || creative.promise;
    const caption = part.slice(0, 14);
    lines.push(`## 场景 ${i + 1}`);
    lines.push(`**旁白**：${part}`);
    lines.push(`**屏幕字**：${caption}`);
    lines.push("");
  }
  return lines.join("\n");
}

function generateStoryboardLocal(input: JobInput, creative: CreativeBrief): Storyboard {
  const sceneCount = Math.max(3, Math.min(6, Math.ceil(input.durationSec / 6)));
  const sceneDur = Math.floor((input.durationSec / sceneCount) * 10) / 10;
  const sentences = splitSentences(input.text);
  const scenes = Array.from({ length: sceneCount }, (_, i) => {
    const start = Math.round(i * sceneDur * 10) / 10;
    const voice = sentences[i] || creative.promise;
    return {
      id: `s${i + 1}`,
      start,
      duration: i === sceneCount - 1 ? input.durationSec - start : sceneDur,
      visual: `场景 ${i + 1}：${voice.slice(0, 20)}`,
      voiceover: voice,
      caption: voice.slice(0, 14),
      motion: "标题上移淡入，字幕延迟出现",
      assetNeed: "text" as const,
    };
  });

  return {
    meta: {
      durationSec: input.durationSec,
      aspectRatio: input.aspectRatio,
      fps: 30,
    },
    scenes,
  };
}

export async function generateCreative(input: JobInput): Promise<CreativeBrief> {
  if (useOffline()) return generateCreativeLocal(input);

  const user = [
    `输入类型：${input.inputType}`,
    `平台：${input.platform}`,
    `画幅：${input.aspectRatio}`,
    `时长：${input.durationSec} 秒`,
    `风格：${styleLabel(input.style)}`,
    `模式：${input.mode}`,
    "",
    "用户内容：",
    input.text || "(无文本，仅有素材)",
  ].join("\n");

  try {
    const raw = await chat(CREATIVE_SYSTEM, user, true);
    return parseJson<CreativeBrief>(raw);
  } catch (err) {
    if (useOffline()) return generateCreativeLocal(input);
    throw err;
  }
}

export async function generateScript(
  input: JobInput,
  creative: CreativeBrief,
): Promise<string> {
  if (useOffline()) return generateScriptLocal(input, creative);

  const maxChars = Math.round(input.durationSec * 4.5);
  const system = `你是短视频脚本作者。输出 Markdown，不要 JSON。
要求：
- 总旁白字数约 ${maxChars} 字（时长 ${input.durationSec} 秒）
- 每 3-5 秒一个段落，用 ## 场景标题
- 每段包含 **旁白** 和 **屏幕字** 两行
- 屏幕字每行不超过 14 个中文字符
- 开头 3 秒必须有强钩子`;

  const user = [
    "创意 brief：",
    JSON.stringify(creative, null, 2),
    "",
    "原始输入：",
    input.text,
  ].join("\n");

  return chat(system, user, false);
}

export async function generateStoryboard(
  input: JobInput,
  creative: CreativeBrief,
  script: string,
): Promise<Storyboard> {
  if (useOffline()) return generateStoryboardLocal(input, creative);

  const system = `你是分镜导演。必须输出 JSON，不要解释。
结构：
{
  "meta": {"durationSec": number, "aspectRatio": string, "fps": 30},
  "scenes": [
    {
      "id": "s1",
      "start": 0,
      "duration": 4,
      "visual": "画面描述",
      "voiceover": "旁白",
      "caption": "屏幕字幕",
      "motion": "动效/镜头运动",
      "assetNeed": "text|image|video|generated"
    }
  ]
}
规则：场景连续无空隙，总时长等于 ${input.durationSec} 秒，画幅 ${input.aspectRatio}。`;

  const user = [
    "创意：",
    JSON.stringify(creative, null, 2),
    "",
    "脚本：",
    script,
  ].join("\n");

  const raw = await chat(system, user, true);
  const board = parseJson<Storyboard>(raw);

  if (!board.scenes?.length) {
    throw new Error("分镜生成失败：无场景");
  }

  board.meta = {
    durationSec: input.durationSec,
    aspectRatio: input.aspectRatio,
    fps: 30,
  };

  return board;
}

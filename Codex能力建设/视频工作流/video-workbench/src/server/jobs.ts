import fs from "node:fs/promises";
import path from "node:path";
import type { JobInput, JobRecord, StageInfo, StageName } from "../shared/types.js";
import { PIPELINE_STAGES } from "./schemas.js";
import {
  getJobDir,
  getOutputRoot,
  nextJobId,
  readJson,
  writeJson,
} from "./utils.js";

function createStages(names: readonly StageName[]): StageInfo[] {
  return names.map((name) => ({
    name,
    status: name === "queued" ? "running" : "pending",
  }));
}

function artifactUrls(jobId: string): JobRecord["artifacts"] {
  const base = `/jobs/${jobId}`;
  return {
    creative: `${base}/creative.json`,
    script: `${base}/script.md`,
    storyboard: `${base}/storyboard.json`,
    hyperframes: `${base}/hyperframes/index.html`,
    preview: `${base}/renders/preview.mp4`,
    final: `${base}/renders/final.mp4`,
    report: `${base}/report.html`,
  };
}

export async function listJobIds(): Promise<string[]> {
  const root = getOutputRoot();
  try {
    const entries = await fs.readdir(root, { withFileTypes: true });
    return entries.filter((e) => e.isDirectory()).map((e) => e.name);
  } catch {
    return [];
  }
}

export async function createJob(input: JobInput): Promise<JobRecord> {
  const root = getOutputRoot();
  const existing = await listJobIds();
  const jobId = nextJobId(existing);
  const jobDir = getJobDir(jobId);

  await fs.mkdir(jobDir, { recursive: true });
  await fs.mkdir(path.join(jobDir, "prompts"), { recursive: true });
  await fs.mkdir(path.join(jobDir, "assets"), { recursive: true });
  await fs.mkdir(path.join(jobDir, "renders"), { recursive: true });
  await fs.mkdir(path.join(jobDir, "subtitles"), { recursive: true });

  const now = new Date().toISOString();
  const job: JobRecord = {
    jobId,
    status: "queued",
    input,
    stages: createStages(PIPELINE_STAGES),
    artifacts: artifactUrls(jobId),
    createdAt: now,
    updatedAt: now,
  };

  await writeJson(path.join(jobDir, "input.json"), input);
  await writeJson(path.join(jobDir, "job.json"), job);
  await writeJson(path.join(jobDir, "stage.json"), { stages: job.stages, status: job.status });

  return job;
}

export async function getJob(jobId: string): Promise<JobRecord | null> {
  const jobDir = getJobDir(jobId);
  const job = await readJson<JobRecord>(path.join(jobDir, "job.json"));
  if (!job) return null;

  const stageFile = await readJson<{ stages: StageInfo[]; status: StageName }>(
    path.join(jobDir, "stage.json"),
  );
  if (stageFile) {
    job.stages = stageFile.stages;
    job.status = stageFile.status;
  }

  const artifacts = artifactUrls(jobId);
  for (const [key, url] of Object.entries(artifacts)) {
    if (!url) continue;
    const rel = url.replace(`/jobs/${jobId}/`, "");
    const filePath = path.join(jobDir, rel);
    try {
      await fs.access(filePath);
      (artifacts as Record<string, string | null>)[key] = url;
    } catch {
      (artifacts as Record<string, string | null>)[key] = null;
    }
  }
  job.artifacts = artifacts;

  return job;
}

export async function saveJob(job: JobRecord): Promise<void> {
  const jobDir = getJobDir(job.jobId);
  job.updatedAt = new Date().toISOString();
  await writeJson(path.join(jobDir, "job.json"), job);
  await writeJson(path.join(jobDir, "stage.json"), {
    stages: job.stages,
    status: job.status,
  });
}

export function findStage(job: JobRecord, name: StageName): StageInfo {
  const stage = job.stages.find((s) => s.name === name);
  if (!stage) throw new Error(`未知阶段: ${name}`);
  return stage;
}

export async function getLatestJobId(): Promise<string | null> {
  const ids = await listJobIds();
  if (!ids.length) return null;
  return ids.sort().at(-1) ?? null;
}

export function getJobDirPath(jobId: string): string {
  return getJobDir(jobId);
}

export function getOutputRootPath(): string {
  return getOutputRoot();
}

import cors from "cors";
import dotenv from "dotenv";
import express from "express";
import { exec } from "node:child_process";
import fs from "node:fs/promises";
import path from "node:path";
import { promisify } from "node:util";
import { fileURLToPath } from "node:url";
import multer from "multer";
import { checkFfmpeg } from "./adapters/ffmpeg.js";
import {
  createJob,
  getJob,
  getJobDirPath,
  getLatestJobId,
  getOutputRootPath,
  saveJob,
} from "./jobs.js";
import { cancelJob, runPipeline } from "./pipeline.js";
import { normalizeJobInput, validateJobInput } from "./schemas.js";
import type { EnvConfig } from "../shared/types.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(__dirname, "../..");

// override：启动 shell 可能带着失效的 OPENAI_BASE_URL/KEY（如已停服的中转），以 .env 为准
dotenv.config({ path: path.join(projectRoot, ".env"), override: true });

const execAsync = promisify(exec);
const app = express();
const PORT = Number(process.env.PORT || 3456);

app.use(cors());
app.use(express.json({ limit: "2mb" }));

const upload = multer({ dest: path.join(projectRoot, "tmp_uploads") });

async function buildEnvConfig(): Promise<EnvConfig> {
  return {
    openai: Boolean(process.env.OPENAI_API_KEY?.trim()),
    muapi: Boolean(process.env.MUAPI_KEY?.trim()),
    elevenlabs: Boolean(process.env.ELEVENLABS_API_KEY?.trim()),
    volcengine: Boolean(process.env.VOLCENGINE_API_KEY?.trim()),
    outputRoot: getOutputRootPath(),
    ffmpeg: await checkFfmpeg(),
    nodeVersion: process.version,
  };
}

app.get("/api/config", async (_req, res) => {
  res.json(await buildEnvConfig());
});

app.get("/api/jobs/latest", async (_req, res) => {
  const jobId = await getLatestJobId();
  if (!jobId) return res.status(404).json({ error: "暂无任务" });
  const job = await getJob(jobId);
  res.json(job);
});

app.post("/api/jobs", upload.array("files"), async (req, res) => {
  try {
    const input = normalizeJobInput(req.body as Record<string, unknown>);
    const validationError = validateJobInput(input);
    if (validationError) {
      return res.status(400).json({ error: validationError });
    }

    if (!process.env.OPENAI_API_KEY?.trim()) {
      return res.status(400).json({ error: "缺少 OPENAI_API_KEY，不能生成脚本分镜" });
    }

    const files = (req.files as Express.Multer.File[] | undefined) || [];
    const job = await createJob(input);

    if (files.length) {
      const assetsDir = path.join(getJobDirPath(job.jobId), "assets");
      const saved: string[] = [];
      for (const file of files) {
        const dest = path.join(assetsDir, file.originalname);
        await fs.rename(file.path, dest);
        saved.push(`assets/${file.originalname}`);
      }
      job.input.assets = saved;
      await saveJob(job);
    }

    const scriptOnly = req.body?.scriptOnly === true || req.body?.scriptOnly === "true";

    void runPipeline(job, { scriptOnly }).catch((err) => {
      console.error(`Pipeline error ${job.jobId}:`, err);
    });

    res.status(201).json({ jobId: job.jobId, status: job.status });
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    res.status(500).json({ error: message });
  }
});

app.get("/api/jobs/:jobId", async (req, res) => {
  const job = await getJob(req.params.jobId);
  if (!job) return res.status(404).json({ error: "任务不存在" });
  res.json(job);
});

app.post("/api/jobs/:jobId/cancel", async (req, res) => {
  const job = await getJob(req.params.jobId);
  if (!job) return res.status(404).json({ error: "任务不存在" });
  job.cancelled = true;
  await saveJob(job);
  cancelJob(req.params.jobId);
  res.json({ ok: true, jobId: job.jobId });
});

app.post("/api/jobs/:jobId/retry", async (req, res) => {
  const job = await getJob(req.params.jobId);
  if (!job) return res.status(404).json({ error: "任务不存在" });
  job.cancelled = false;
  job.error = undefined;
  await saveJob(job);
  void runPipeline(job).catch((err) => console.error(err));
  res.json({ ok: true, jobId: job.jobId });
});

app.post("/api/jobs/:jobId/open-dir", async (req, res) => {
  const dir = getJobDirPath(req.params.jobId);
  try {
    if (process.platform === "darwin") {
      await execAsync(`open "${dir}"`);
    }
    res.json({ path: dir, opened: process.platform === "darwin" });
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    res.json({ path: dir, opened: false, error: message });
  }
});

app.use(
  "/jobs",
  express.static(getOutputRootPath(), {
    fallthrough: true,
    setHeaders(res, filePath) {
      if (filePath.endsWith(".mp4")) {
        res.setHeader("Content-Type", "video/mp4");
      }
    },
  }),
);

if (process.env.NODE_ENV === "production") {
  const webDir = path.join(projectRoot, "dist/web");
  app.use(express.static(webDir));
  app.get("*", (_req, res) => {
    res.sendFile(path.join(webDir, "index.html"));
  });
}

app.listen(PORT, async () => {
  const cfg = await buildEnvConfig();
  console.log(`视频生成工作台 API → http://127.0.0.1:${PORT}`);
  console.log(`输出目录 → ${cfg.outputRoot}`);
  console.log(
    `密钥: OPENAI=${cfg.openai ? "已配置" : "未配置"} FFmpeg=${cfg.ffmpeg ? "OK" : "缺失"}`,
  );
});

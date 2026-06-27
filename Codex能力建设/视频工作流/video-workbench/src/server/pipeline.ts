import path from "node:path";
import type { CreativeBrief, JobRecord, StageName, Storyboard } from "../shared/types.js";
import { probeVideo } from "./adapters/ffmpeg.js";
import {
  inspectHyperframes,
  lintHyperframes,
  renderHyperframes,
  writeHyperframesProject,
} from "./adapters/hyperframes.js";
import {
  generateCreative,
  generateScript,
  generateStoryboard,
} from "./adapters/llm.js";
import { generatePrompts } from "./adapters/seedance.js";
import { generateSceneImages } from "./adapters/images.js";
import { addAudioTrack } from "./adapters/audio.js";
import { findStage, getJobDirPath, saveJob } from "./jobs.js";
import { PIPELINE_STAGES, SCRIPT_ONLY_STAGES } from "./schemas.js";
import { generateReport } from "./report.js";
import { readJson, readText, writeJson, writeText } from "./utils.js";

const running = new Map<string, AbortController>();

export function cancelJob(jobId: string): boolean {
  const ctrl = running.get(jobId);
  if (!ctrl) return false;
  ctrl.abort();
  return true;
}

async function setStage(
  job: JobRecord,
  name: StageName,
  patch: Partial<ReturnType<typeof findStage>>,
): Promise<void> {
  const stage = findStage(job, name);
  Object.assign(stage, patch);
  job.status = name;
  await saveJob(job);
}

async function completeStage(job: JobRecord, name: StageName, log?: string, artifact?: string) {
  await setStage(job, name, {
    status: "done",
    finishedAt: new Date().toISOString(),
    log,
    artifact,
  });
}

async function failStage(job: JobRecord, name: StageName, error: string) {
  const stage = findStage(job, name);
  stage.status = "failed";
  stage.error = error;
  stage.finishedAt = new Date().toISOString();
  job.status = name;
  job.error = error;
  await saveJob(job);
}

export async function runPipeline(
  job: JobRecord,
  options: { scriptOnly?: boolean } = {},
): Promise<void> {
  const jobId = job.jobId;
  const jobDir = getJobDirPath(jobId);
  const ctrl = new AbortController();
  running.set(jobId, ctrl);

  const stages = options.scriptOnly ? SCRIPT_ONLY_STAGES : PIPELINE_STAGES;

  const checkAbort = () => {
    if (ctrl.signal.aborted || job.cancelled) {
      throw new Error("任务已取消");
    }
  };

  let creative: CreativeBrief | null = null;
  let script = "";
  let storyboard: Storyboard | null = null;

  try {
    for (const stageName of stages) {
      checkAbort();

      if (stageName === "queued") {
        await completeStage(job, "queued", "任务已入队");
        continue;
      }

      if (stageName === "done") {
        job.status = "done";
        await saveJob(job);
        continue;
      }

      await setStage(job, stageName, {
        status: "running",
        startedAt: new Date().toISOString(),
      });

      switch (stageName) {
        case "creative": {
          creative = await generateCreative(job.input);
          await writeJson(path.join(jobDir, "creative.json"), creative);
          await completeStage(job, "creative", "创意 brief 已生成", "creative.json");
          break;
        }
        case "script": {
          if (!creative) creative = (await readJson(path.join(jobDir, "creative.json")))!;
          script = await generateScript(job.input, creative);
          await writeText(path.join(jobDir, "script.md"), script);
          await completeStage(job, "script", "脚本已生成", "script.md");
          break;
        }
        case "storyboard": {
          if (!creative) creative = (await readJson(path.join(jobDir, "creative.json")))!;
          if (!script) script = (await readText(path.join(jobDir, "script.md"))) || "";
          storyboard = await generateStoryboard(job.input, creative, script);
          await writeJson(path.join(jobDir, "storyboard.json"), storyboard);
          await completeStage(job, "storyboard", "分镜已生成", "storyboard.json");
          break;
        }
        case "prompts": {
          if (!storyboard) storyboard = (await readJson(path.join(jobDir, "storyboard.json")))!;
          const artifact = await generatePrompts(jobDir, storyboard);
          await completeStage(job, "prompts", "Seedance 提示词已写入", artifact);
          break;
        }
        case "assets": {
          if (job.input.mode === "ai_image") {
            if (!storyboard) storyboard = (await readJson(path.join(jobDir, "storyboard.json")))!;
            const results = await generateSceneImages(jobDir, job.input, storyboard, (d, t) => {
              const stage = findStage(job, "assets");
              stage.log = `场景图生成中 ${d}/${t}`;
              void saveJob(job);
            });
            checkAbort();
            const okCount = results.filter((r) => r.relPath).length;
            const failed = results.filter((r) => !r.relPath);
            const failNote = failed.length
              ? `；${failed.map((f) => f.sceneId).join(",")} 失败将用色块降级`
              : "";
            await completeStage(
              job,
              "assets",
              `场景图 ${okCount}/${results.length} 张已生成${failNote}`,
              "assets/scenes/",
            );
          } else if (job.input.mode === "local_motion") {
            await setStage(job, "assets", {
              status: "skipped",
              log: "本地动效模式：跳过外部素材生成",
              finishedAt: new Date().toISOString(),
            });
            await saveJob(job);
          } else {
            await failStage(
              job,
              "assets",
              `${job.input.mode} 模式尚未在本版本实现，请使用「AI 图片画报」或「纯文字动效」`,
            );
            return;
          }
          break;
        }
        case "composition": {
          if (!storyboard) storyboard = (await readJson(path.join(jobDir, "storyboard.json")))!;
          const artifact = await writeHyperframesProject(jobId, jobDir, job.input, storyboard);
          await completeStage(job, "composition", "HyperFrames 工程已生成", artifact);
          break;
        }
        case "validate": {
          const hfDir = path.join(jobDir, "hyperframes");
          const lintLog = await lintHyperframes(hfDir);
          checkAbort();
          const inspectLog = await inspectHyperframes(hfDir);
          await completeStage(job, "validate", `${lintLog}\n${inspectLog}`, "lint.json");
          break;
        }
        case "render": {
          const hfDir = path.join(jobDir, "hyperframes");
          const previewPath = path.join(jobDir, "renders", "preview.mp4");
          const finalPath = path.join(jobDir, "renders", "final.mp4");
          const previewLog = await renderHyperframes(hfDir, previewPath, "draft");
          checkAbort();
          const finalLog = await renderHyperframes(hfDir, finalPath, "high");
          checkAbort();
          // 渲染产物无声，预览和成片都混入逐场景配音 + BGM；失败不阻塞出片
          let audioLog = "";
          try {
            if (!storyboard) storyboard = (await readJson(path.join(jobDir, "storyboard.json")))!;
            audioLog = await addAudioTrack(jobDir, job.input, storyboard, [finalPath, previewPath]);
          } catch (err) {
            audioLog = `音频跳过: ${err instanceof Error ? err.message : String(err)}`;
          }
          await completeStage(
            job,
            "render",
            `${previewLog}\n${finalLog}\n音频: ${audioLog}`,
            "renders/final.mp4",
          );
          break;
        }
        case "package": {
          if (!creative) creative = (await readJson(path.join(jobDir, "creative.json")))!;
          if (!storyboard) storyboard = (await readJson(path.join(jobDir, "storyboard.json")))!;
          const scriptContent = (await readText(path.join(jobDir, "script.md"))) || "";
          let probeSummary = "";
          try {
            const probe = await probeVideo(path.join(jobDir, "renders", "final.mp4"));
            probeSummary = `ffprobe: duration=${probe.duration}s, ${probe.width}x${probe.height}`;
          } catch (e) {
            probeSummary = `ffprobe 跳过: ${e instanceof Error ? e.message : String(e)}`;
          }
          await generateReport(job, creative, scriptContent, storyboard, probeSummary);
          await completeStage(job, "package", probeSummary, "report.html");
          break;
        }
        default:
          break;
      }
    }

    job.status = "done";
    await saveJob(job);
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    const current = job.status;
    if (current !== "done") {
      await failStage(job, current, message);
    }
  } finally {
    running.delete(jobId);
  }
}

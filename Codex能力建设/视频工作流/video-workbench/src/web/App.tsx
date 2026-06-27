import { useCallback, useEffect, useMemo, useState } from "react";
import type { EnvConfig, JobRecord, StageInfo } from "@shared/types";

const STAGE_LABELS: Record<string, string> = {
  queued: "排队",
  creative: "创意定位",
  script: "文案脚本",
  storyboard: "分镜表",
  prompts: "AI 提示词",
  assets: "素材生成",
  composition: "工程合成",
  validate: "校验",
  render: "渲染",
  package: "归档",
  done: "完成",
};

const STATUS_LABELS: Record<string, string> = {
  pending: "等待",
  running: "运行中",
  done: "完成",
  failed: "失败",
  skipped: "跳过",
};

const SAMPLE_TEXT = `阅海校区六一亲子篮球活动即将开启。这是一场专为 4-12 岁孩子和家长设计的运动体验日：专业教练带队热身，亲子协作闯关，现场还有趣味投篮挑战和小礼品。活动强调安全、快乐、有收获——让孩子在运动中建立自信，也让家长看见鲸锐体育标准化教学的专业度。名额有限，欢迎提前预约到场。`;

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data as T;
}

export default function App() {
  const [config, setConfig] = useState<EnvConfig | null>(null);
  const [job, setJob] = useState<JobRecord | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [inputType, setInputType] = useState("article");
  const [text, setText] = useState(SAMPLE_TEXT);
  const [platform, setPlatform] = useState("douyin");
  const [durationSec, setDurationSec] = useState(30);
  const [style, setStyle] = useState("professional");
  const [mode, setMode] = useState("ai_image");
  const [files, setFiles] = useState<FileList | null>(null);

  const aspectRatio = useMemo(() => {
    const map: Record<string, string> = {
      douyin: "9:16",
      channels: "9:16",
      bilibili: "16:9",
      xiaohongshu: "3:4",
      square: "1:1",
    };
    return map[platform] || "9:16";
  }, [platform]);

  const loadConfig = useCallback(async () => {
    const cfg = await fetchJson<EnvConfig>("/api/config");
    setConfig(cfg);
  }, []);

  const pollJob = useCallback(async (jobId: string) => {
    const data = await fetchJson<JobRecord>(`/api/jobs/${jobId}`);
    setJob(data);
    return data;
  }, []);

  useEffect(() => {
    void loadConfig();
  }, [loadConfig]);

  useEffect(() => {
    if (!job || job.status === "done" || job.error) return;
    const timer = setInterval(() => {
      void pollJob(job.jobId).catch(() => undefined);
    }, 2000);
    return () => clearInterval(timer);
  }, [job, pollJob]);

  const submit = async (scriptOnly = false) => {
    setBusy(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("inputType", inputType);
      form.append("text", text);
      form.append("platform", platform);
      form.append("aspectRatio", aspectRatio);
      form.append("durationSec", String(durationSec));
      form.append("style", style);
      form.append("mode", mode);
      form.append("scriptOnly", String(scriptOnly));
      if (files) {
        Array.from(files).forEach((f) => form.append("files", f));
      }

      const created = await fetchJson<{ jobId: string }>("/api/jobs", {
        method: "POST",
        body: form,
      });
      await pollJob(created.jobId);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const resumeLast = async () => {
    setError(null);
    try {
      const latest = await fetchJson<JobRecord>("/api/jobs/latest");
      setJob(latest);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  };

  const openOutputDir = async () => {
    if (!job) return;
    const data = await fetchJson<{ path: string; opened?: boolean }>(
      `/api/jobs/${job.jobId}/open-dir`,
      { method: "POST" },
    );
    if (!data.opened) {
      setError(`输出目录：${data.path}`);
    } else {
      setError(null);
    }
  };

  const retryJob = async () => {
    if (!job) return;
    setBusy(true);
    try {
      await fetchJson(`/api/jobs/${job.jobId}/retry`, { method: "POST" });
      await pollJob(job.jobId);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const failedStage = job?.stages.find((s) => s.status === "failed");

  return (
    <div className="shell">
      <header className="topbar">
        <div>
          <h1>AI 视频生成工作台</h1>
          <p>文字 → 脚本分镜 → HyperFrames → MP4 · 本机单用户生产工具</p>
        </div>
        {config && (
          <div className="env-board">
            <div className="env-item">
              <strong>OPENAI_API_KEY</strong>
              <span className={config.openai ? "ok" : "no"}>
                {config.openai ? "已配置" : "未配置"}
              </span>
            </div>
            <div className="env-item">
              <strong>MUAPI_KEY</strong>
              <span className={config.muapi ? "ok" : "no"}>
                {config.muapi ? "已配置" : "未配置"}
              </span>
            </div>
            <div className="env-item">
              <strong>FFmpeg</strong>
              <span className={config.ffmpeg ? "ok" : "no"}>
                {config.ffmpeg ? "可用" : "缺失"}
              </span>
            </div>
            <div className="env-item">
              <strong>输出目录</strong>
              <span>{config.outputRoot.split("/").slice(-2).join("/")}</span>
            </div>
          </div>
        )}
      </header>

      <div className="layout">
        <section className="panel">
          <div className="panel-head">输入</div>
          <div className="panel-body">
            <div className="field">
              <label>输入类型</label>
              <select value={inputType} onChange={(e) => setInputType(e.target.value)}>
                <option value="article">文章 / 推文</option>
                <option value="idea">主题想法</option>
                <option value="talking_head">真人口播素材</option>
                <option value="column">固定栏目</option>
                <option value="ai_drama">AI 广告短剧</option>
              </select>
            </div>

            <div className="field">
              <label>文本内容</label>
              <textarea value={text} onChange={(e) => setText(e.target.value)} />
            </div>

            <div className="field">
              <label>上传素材（视频 / 图片 / 音频）</label>
              <input
                type="file"
                multiple
                accept="video/*,image/*,audio/*,.srt"
                onChange={(e) => setFiles(e.target.files)}
              />
            </div>

            <div className="field-row">
              <div className="field">
                <label>平台</label>
                <select value={platform} onChange={(e) => setPlatform(e.target.value)}>
                  <option value="douyin">抖音 9:16</option>
                  <option value="channels">视频号 9:16</option>
                  <option value="bilibili">B站 16:9</option>
                  <option value="xiaohongshu">小红书 3:4</option>
                  <option value="square">方形 1:1</option>
                </select>
              </div>
              <div className="field">
                <label>时长</label>
                <select
                  value={durationSec}
                  onChange={(e) => setDurationSec(Number(e.target.value))}
                >
                  <option value={15}>15 秒</option>
                  <option value={30}>30 秒</option>
                  <option value={60}>60 秒</option>
                  <option value={180}>3 分钟</option>
                </select>
              </div>
            </div>

            <div className="field-row">
              <div className="field">
                <label>风格</label>
                <select value={style} onChange={(e) => setStyle(e.target.value)}>
                  <option value="inspirational">热血励志</option>
                  <option value="family">温情亲子</option>
                  <option value="professional">专业权威</option>
                  <option value="documentary">纪录片真实</option>
                  <option value="lively">轻松活泼</option>
                </select>
              </div>
              <div className="field">
                <label>生成模式</label>
                <select value={mode} onChange={(e) => setMode(e.target.value)}>
                  <option value="ai_image">AI 图片画报（推荐）</option>
                  <option value="local_motion">纯文字动效 MP4</option>
                  <option value="ai_enhanced">AI 素材增强</option>
                  <option value="live_edit">真人剪辑</option>
                  <option value="batch_column">批量栏目</option>
                </select>
              </div>
            </div>

            <div className="actions">
              <button className="primary" disabled={busy} onClick={() => void submit(false)}>
                生成视频
              </button>
              <button disabled={busy} onClick={() => void submit(true)}>
                只生成脚本分镜
              </button>
              <button disabled={busy} onClick={() => void resumeLast()}>
                继续上次任务
              </button>
              <button disabled={!job} onClick={() => void openOutputDir()}>
                打开输出目录
              </button>
            </div>

            {error && <div className="alert error">{error}</div>}
            {!config?.openai && (
              <div className="alert info">请在后端 .env 配置 OPENAI_API_KEY 后才能生成脚本分镜。</div>
            )}
          </div>
        </section>

        <section className="panel">
          <div className="panel-head">进度与产物</div>
          <div className="panel-body">
            {job ? (
              <>
                <div className="alert info">
                  任务 {job.jobId} · 当前阶段 {STAGE_LABELS[job.status] || job.status}
                </div>

                <div className="stages">
                  {job.stages
                    .filter((s) => s.name !== "done")
                    .map((stage: StageInfo) => (
                      <div className="stage" key={stage.name}>
                        <span className="stage-name">{STAGE_LABELS[stage.name] || stage.name}</span>
                        <span className={`badge ${stage.status}`}>
                          {STATUS_LABELS[stage.status] || stage.status}
                        </span>
                        <span className="stage-log" title={stage.log || stage.error}>
                          {stage.error || stage.log || stage.artifact || "—"}
                        </span>
                        {stage.artifact && job.artifacts && (
                          <a href={`/jobs/${job.jobId}/${stage.artifact}`} target="_blank" rel="noreferrer">
                            打开
                          </a>
                        )}
                      </div>
                    ))}
                </div>

                {failedStage && (
                  <div style={{ marginTop: 12 }}>
                    <button onClick={() => void retryJob()} disabled={busy}>
                      重试失败阶段
                    </button>
                  </div>
                )}

                <div className="artifacts">
                  {job.artifacts?.script && (
                    <div className="artifact-card">
                      <strong>脚本</strong>
                      <a href={job.artifacts.script} target="_blank" rel="noreferrer">
                        script.md
                      </a>
                    </div>
                  )}
                  {job.artifacts?.storyboard && (
                    <div className="artifact-card">
                      <strong>分镜</strong>
                      <a href={job.artifacts.storyboard} target="_blank" rel="noreferrer">
                        storyboard.json
                      </a>
                    </div>
                  )}
                  {job.artifacts?.report && (
                    <div className="artifact-card">
                      <strong>报告</strong>
                      <a href={job.artifacts.report} target="_blank" rel="noreferrer">
                        report.html
                      </a>
                    </div>
                  )}
                  {job.artifacts?.hyperframes && (
                    <div className="artifact-card">
                      <strong>HyperFrames</strong>
                      <a href={job.artifacts.hyperframes} target="_blank" rel="noreferrer">
                        index.html
                      </a>
                    </div>
                  )}
                </div>

                <div className="preview-grid">
                  {job.artifacts?.preview && (
                    <div>
                      <strong style={{ fontSize: 12, color: "var(--muted)" }}>预览</strong>
                      <video src={job.artifacts.preview} controls playsInline />
                    </div>
                  )}
                  {job.artifacts?.final && (
                    <div>
                      <strong style={{ fontSize: 12, color: "var(--muted)" }}>成片</strong>
                      <video src={job.artifacts.final} controls playsInline />
                    </div>
                  )}
                </div>
              </>
            ) : (
              <p style={{ color: "var(--muted)", margin: 0 }}>
                填写左侧输入后点击「生成视频」，进度与产物将显示在这里。
              </p>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}

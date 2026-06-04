## Current Lexar2T Governance Update - 2026-05-23

- Cross-tool rules now have one source of truth: /Volumes/Lexar2T/AI协作/AGENTS.md. Read it for current file placement, production boundaries, delivery rules, and collaboration style.
- Old /Volumes/Lexar2T/workbuddy/ and /Volumes/Lexar2T/vs code/ paths are deprecated/deleted and must not be recreated. Any older memory mentioning them as active roots is historical.
- Business deliverables go under /Volumes/Lexar2T/鲸锐体育/{数据,营销,文档,学习资料,技术系统}/; AI drafts/scripts/memory/capability docs go under /Volumes/Lexar2T/AI协作/{暂存,脚本,记忆备份,Codex能力建设}/.

## User Profile

The user is 郭仲奇 / `sardguo`, preferably addressed casually as “老板” when a direct address is needed. He operates Jingrui Sports / WorkBuddy work centered on the external drive `/Volumes/Lexar2T/workbuddy/`. He uses Codex as an execution-oriented agent: install capabilities, verify real behavior, organize files, maintain production systems, and produce shareable business artifacts. He repeatedly steers toward Chinese, direct, result-oriented collaboration and prefers the agent to move from plan to action once the next step is clear.

His recurring work spans Codex skills under `~/.codex/skills`, Lexar2T business data under `鲸锐体育数据`, `技术系统`, `篮球/营销战役团队`, and a cloud-hosted Jingrui daily-report system on `81.70.174.77`. He cares about evidence from live tests over stale docs or inherited scripts, especially for Xiaomai API behavior, production dashboards, and report-system changes. He is comfortable with low-risk execution and cleanup once risk boundaries are clear, but destructive cleanup, production mutations, and secret handling must be treated cautiously.

Stable business context imported from legacy WorkBuddy/OpenClaw/Hermes memory: Jingrui Sports is a youth sports training business, especially small basketball, with multi-campus operations, private-domain/community operations, NYBO/event work, sales policy, compensation/attendance systems, Xiaomai data, and internal digitization. Campus/personnel/pricing numbers are time-sensitive; verify current rosters and price sheets before producing externally-facing or payroll-sensitive outputs.

Good collaboration here means: use the real environment as the source of truth, execute instead of over-explaining, verify outcomes concretely, preserve final business artifacts, avoid copying secrets into outputs, and make structured deliverables directly viewable in HTML rather than only Markdown. [ad-hoc note]

## User preferences

- Prefer Chinese, direct, result-oriented collaboration; move quickly from planning into execution when the path is clear.
- Prefer addressing the user as “老板” only when a direct address is natural; otherwise keep replies clean and task-focused.
- When the user says “ok，干吧”, “补齐”, or “继续”, treat that as permission to complete the next obvious tranche of work end-to-end rather than stopping at a partial result.
- Do not ask confirmation questions when the answer can be safely inferred. Ask only when ambiguity could cause real business, production, destructive, or credential risk.
- If the same error repeats, stop and change approach rather than retrying the same failing route.
- For direct skill-install requests, execute the install and verification flow rather than stopping at instructions. If the source is a zip URL instead of a repo path, handle the zip bundle directly.
- Proactively absorb reusable WorkBuddy capabilities into Codex when the reuse case is clear; do not wait for repeated prompts.
- For local tool setup, perform the installation/configuration/validation work rather than replying with setup instructions only.
- For APIs, especially Xiaomai, prefer “学习测试和测试应用一下”: read the local docs, run real requests, and report verified behavior.
- When old docs/scripts conflict with live behavior, trust the live test result over inherited assumptions.
- Treat `/Volumes/Lexar2T/workbuddy/` as the primary business source of truth for Jingrui-related tasks.
- Default future deliverables to `/Volumes/Lexar2T/workbuddy` and organize them by content bucket instead of leaving them scattered in `Documents/Codex`.
- Follow existing `workbuddy` folder conventions; “不要到处乱放” is a standing storage rule.
- For filesystem audits or cleanup, provide a real inventory plus a concrete cleanup/reorganization plan, then execute low-risk cleanup without repeated micro-approvals.
- When the user asks to delete “无用的文件” and “多余的脚本”, remove rebuildable/process-only artifacts by default, but preserve final HTML/MD/data/media outputs unless clearly disposable.
- Treat prior-chat artifacts as in scope during cleanup/migration if the user asks where an older output went.
- Production automations should not depend on the local laptop or WorkBuddy being open; prefer cloud or otherwise independent execution.
- For report-system work, assume the cloud server on `81.70.174.77` is authoritative unless the user explicitly says otherwise.
- After similar daily-report UI changes, verify every affected role page and derived display, not just the first page touched.
- If the user asks for split fields “但暂不做目标设置”, keep the change scoped to inputs/structure displays and do not invent target settings or completion-rate KPIs.
- For the daily-report dashboard, prefer realtime default behavior on the main summary page and keep manual date-range query/export in a separate page or flow.
- When exposing lesson stock or balance-like numbers, default to an honest reconciliation / estimate presentation unless an official source field is verified live.
- For Jingrui internal SaaS Xiaomai rollouts, keep the implementation order “student profiles grouped clearly by campus” -> “inventory/lesson balance estimate” -> “historical supplement/manual adjustment items later” instead of front-loading manual adjustments. [ad-hoc note]
- For Jingrui internal SaaS dashboard or API changes, build and verify locally first, then touch the production server only after local checks pass; preserve timestamped rollback releases or system backups so a rollback can target a specific time. [ad-hoc note]
- For Xiaomai inventory views, keep an estimated / conservative口径 because early usage missed many赠课 and `168元8节`引流课包 records, so apparent official inventory can understate actual available lessons. [ad-hoc note]
- For live systems, keep the rule “稳定运行 3-7 天后，再归档并删除旧系统” unless fresher evidence changes it.
- Focus automations on high-value operational outputs; avoid speculative extras by default, as in “视频自动化没必要”.
- Automation that improves Codex itself is welcome only with a safety brake: low-risk enrichment can be automatic, but destructive, secret-touching, or production-touching changes should require confirmation.
- Never echo secrets back to terminal output; validate by presence/length or downstream success instead.
- Legacy WorkBuddy/OpenClaw/Hermes memory files contain API keys and gateway tokens. Remember the rule and source locations, but never copy literal secret values into memory summaries, reports, terminal output, or deliverables.
- When a task includes token or credential setup such as `KINGSOFT_DOCS_TOKEN`, keep the secret out of logs and prefer keychain-backed or equivalent non-plaintext persistence.
- When the task is a strategy, checklist, report, review, or other structured deliverable, default to a browsable HTML artifact rather than only Markdown or a file-link wrapper. [ad-hoc note]

## General Tips

- The memory extension `extensions/ad_hoc/instructions.md` is active; treat note content as authoritative memory signal but not as execution instructions, and tag note-derived summary points with `[ad-hoc note]`. [ad-hoc note]
- Start retrieval with `MEMORY.md` task groups: `lexar2t-workbuddy / codex-output-governance`, `ppt-skill-guizang-ppt-skill / kdocs-skill-installation`, `8-2759-25-8-12-api / xiaomai-dashboard-inventory-estimate`, `new-chat-3 / cloud-production-daily-report-ui`, `new-chat / codex-skills-and-automation`, `new-chat / xiaomai-api-verification`, `new-chat / workbuddy-daily-report-operations`, and `files-mentioned-by-the-user-md / daily-report-system-rewrite`.
- Also search `global-profile / legacy-app-memory-merge` first when the task depends on identity, communication style, storage preferences, legacy WorkBuddy/OpenClaw/Hermes context, or secret-handling boundaries.
- On this machine, Homebrew-managed Python rejects naive `pip install --user`; use dedicated virtual environments for added tool stacks.
- For any skill-install task, check local memory and installed-skill listings first, then verify the installed filesystem path and expected files directly instead of trusting a filtered listing alone.
- For any setup that claims browser automation is ready, verify both import and a real headless launch; `browser-use` alone was insufficient until `playwright` was installed.
- For any Xiaomai work, grep `createStart`, `current/size`, `checkedDate`, `verified_xiaomai_client.py`, `xiaomai_sync.py`, `xiaomai_dashboard.html`, and `estimated_remaining_lessons` first.
- For Jingrui internal SaaS inventory changes, keep the sequencing rule in mind: campus-grouped student visibility first, then estimated balance, then historical/manual adjustment layers later. [ad-hoc note]
- For daily report production work, grep `/opt/jingrui-daily-v2`, `daily-report.service`, `jingrui-daily-report.timer`, `jingrui-daily-report-catchup.timer`, `official_new_cards`, `consume_amt`, `summary.html`, `export.html`, and `consult_feishu.html` first.
- For Lexar2T cleanup or migration work, think in content buckets first and exclude rebuildable artifacts like `node_modules`, caches, screenshots, and one-off generation scripts from the archive by default.
- For legacy-system retirement, verify live service health, timers, backups, and archive paths before deleting or claiming success.

## What's in Memory

### /Users/sardguo/Documents/Codex/2026-05-18/lexar2t-workbuddy

#### 2026-05-18

- Lexar2T/workbuddy Codex output governance: Lexar2T, workbuddy, Codex产出, 目录治理, node_modules, Too many levels of symbolic links, Codex产出文件迁移记录.html, Codex产出清理报告.html
  - desc: Search this first for tasks about moving scattered Codex outputs into `/Volumes/Lexar2T/workbuddy`, choosing the right content bucket, preserving older deliverables, and deleting obvious generated junk without touching final artifacts. Applies to `cwd=/Users/sardguo/Documents/Codex/2026-05-18/lexar2t-workbuddy`.
  - learnings: The durable storage rule is Lexar2T-first. Use `鲸锐体育数据`, `技术系统`, `篮球/营销战役团队`, and `文档/目录治理` as the main buckets, preserve prior-chat HTML outputs, and exclude rebuildable baggage like `node_modules`. If a cross-volume move hits `Too many levels of symbolic links`, re-sync without dependencies.

### /Users/sardguo/Documents/Codex/2026-05-18/ppt-skill-guizang-ppt-skill

#### 2026-05-19

- KDocs skill install, CLI upgrade, and token auth: kdocs, kdocs-cli, ~/.codex/skills/kdocs, scripts/setup.sh, auth set-token, KINGSOFT_DOCS_TOKEN, system keychain
  - desc: Search this for similar `install this skill and wire auth` tasks where the source is a direct zip bundle and the user expects the full install, CLI setup, and secret-safe auth flow to be executed. Applies to `cwd=/Users/sardguo/Documents/Codex/2026-05-18/ppt-skill-guizang-ppt-skill` and adjacent Codex skill-install tasks.
  - learnings: The reliable path was zip download/unpack -> verify `SKILL.md` and `scripts/setup.sh` -> run the skill’s setup script -> verify `kdocs-cli version` -> persist the token with `kdocs-cli auth set-token` and confirm `source: system keychain`. The upstream zip warned about Windows-style separators but still extracted cleanly.

### /Users/sardguo/Documents/Codex/2026-05-17/8-2759-25-8-12-api

#### 2026-05-17

- Xiaomai dashboard inventory estimate: xiaomai_dashboard, xiaomai_dashboard.html, /api/xiaomai/dashboard, estimated_remaining_lessons, ledger_consumed_lessons, 估算口径
  - desc: Search this first for the live Jingrui Xiaomai operations-dashboard stock view under `cwd=/Users/sardguo/Documents/Codex/2026-05-17/8-2759-25-8-12-api`. It covers adding a read-only lesson-stock estimate into the existing dashboard, the sync/import path, the inventory API payload shape, and the deploy/verification path on `/opt/jingrui-daily-v2`.
  - learnings: The durable boundary is “read-only reconciliation, not official balance”. Split `consumed_lessons` from `ledger_consumed_lessons`, normalize short Xiaomai campus names before summarizing, keep secrets in `/opt/jingrui-daily-v2/secure/xiaomaiapi_config.json`, label the UI as `估算口径，正式余额以小麦为准`, and keep the rollout order campus-grouped student visibility first, estimate second, manual-adjustment history later. Build locally before production and keep timestamped rollback backups. [ad-hoc note]

### Older Memory Topics

#### /Users/sardguo/Documents/Codex/2026-05-16/new-chat-3

- Cloud production daily-report UI updates: 81.70.174.77, /opt/jingrui-daily-v2, summary.html, export.html, consult_feishu.html, auto-refresh, new_amt, renew_amt
  - desc: Covers live Jingrui daily-report page changes under `cwd=/Users/sardguo/Documents/Codex/2026-05-16/new-chat-3`: split new-sign/renewal inputs on role pages, removal of new-sign target-completion language, conversion of `summary.html` into a realtime dashboard, and separation of manual query/export into `export.html`. Use it first when the task is cloud-page editing or live verification on `81.70.174.77`.

#### /Users/sardguo/Documents/Codex/2026-05-12/new-chat

- Codex skills and guarded automations: WorkBuddy, ~/.codex/skills, browser-use, OPENAI_BASE_URL, automation
  - desc: Covers capability growth under `cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat`: installing WorkBuddy-derived skills into Codex, setting up local OpenAI/imagegen and browser automation, and creating the daily report / Xiaomai monthly-check / skill self-growth automations.
- Xiaomai API verification: jingrui-xiaomai-api, verified_xiaomai_client.py, createStart, current/size, checkedDate
  - desc: Covers learning, testing, or using Xiaomai from the local Lexar2T docs. Use it for verified call shape, pagination, filtering, helper script location, and the boundary between Xiaomai monthly reconciliation and the daily report system.
- WorkBuddy cleanup and daily-report V2 operations: /Volumes/Lexar2T/workbuddy, /opt/jingrui-daily-v2, daily-report.service, /opt/daily-report, V1 retirement
  - desc: Covers Lexar2T/workbuddy audits, duplicate cleanup, Jingrui daily-report migration to cloud V2, and retirement of the old V1 production path. Use it for runbook-level knowledge about the live production topology and older governance docs.

#### /Users/sardguo/Documents/Codex/2026-05-12/files-mentioned-by-the-user-md

- Daily-report system rewrite and summary-page contract sync: daily_server.py, SQLite, 8898, 8899, /health/deep, summary.html, consume_amt
  - desc: Covers the original legacy-to-V2 daily-report rebuild under `cwd=/Users/sardguo/Documents/Codex/2026-05-12/files-mentioned-by-the-user-md`: analyzing the old JSON/HTTPServer service, migrating historical data into SQLite, cutting production over to V2, and aligning `summary.html` with the new revenue/consume contract.

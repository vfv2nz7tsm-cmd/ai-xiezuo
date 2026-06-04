# Task Group: lexar2t-ai-collaboration / unified-agents-rules

scope: Stable cross-tool workspace governance after the Lexar2T reorganization on 2026-05-23.
applies_to: all future Codex sessions involving Lexar2T, Jingrui Sports business deliverables, AI collaboration workspace paths, production daily-report boundaries, and file placement; reuse_rule=reuse; always read /Volumes/Lexar2T/AI协作/AGENTS.md as the current single source of truth before acting if path rules matter.

## Task 1: Adopt new Lexar2T unified AGENTS.md as single source of truth, success

### source_files

- /Volumes/Lexar2T/AI协作/AGENTS.md
- User correction on 2026-05-23: old /Volumes/Lexar2T/workbuddy/ and /Volumes/Lexar2T/vs code/ have been deprecated/deleted and must not be recreated.

### keywords

- Lexar2T, AI协作, AGENTS.md, 单一信息源, 鲸锐体育, 数据, 营销, 文档, 学习资料, 技术系统, workbuddy废弃, vs code废弃

## User preferences

- Cross-tool rules are now centralized at /Volumes/Lexar2T/AI协作/AGENTS.md; do not rely on old vs code/AGENTS.md or old WorkBuddy directory conventions.
- Business deliverables default to /Volumes/Lexar2T/鲸锐体育/<对应桶>/, where the buckets are 数据, 营销, 文档, 学习资料, and 技术系统.
- AI drafts or temporary outputs go under /Volumes/Lexar2T/AI协作/暂存/; one-off scripts go under /Volumes/Lexar2T/AI协作/脚本/; memory/rule backups go under /Volumes/Lexar2T/AI协作/记忆备份/; cross-AI capability docs/templates go under /Volumes/Lexar2T/AI协作/Codex能力建设/.
- Never recreate /Volumes/Lexar2T/workbuddy/ or /Volumes/Lexar2T/vs code/; those top-level AI-tool-private directories are deprecated.
- Do not drop scattered files directly in /Volumes/Lexar2T/, desktop, Documents, or the AI collaboration root.

## Reusable knowledge

- Current Lexar2T structure: /Volumes/Lexar2T/鲸锐体育/ is the only business root; /Volumes/Lexar2T/AI协作/ is the only AI workspace. Other roots such as 光耀集团/, 安康通资料/, 德佑门店资料/, and 工具杂项/ should be left alone unless explicitly requested.
- The production Jingrui Daily Report source remains cloud-only at 81.70.174.77:/opt/jingrui-daily-v2, port 8898, service daily-report.service. Local files are not authoritative production source.
- For production daily-report feature additions, prefer routes/<feature>.py with @register_route, import it in routes/__init__.py, and keep route_table.py separate because systemd runs the main module as __main__.
- Work logs are required after substantial work and should be appended in the AI memory directory, then periodically backed up to /Volumes/Lexar2T/AI协作/记忆备份/.

## Failures and how to do differently

- Symptom: future outputs or handoff docs land under /Volumes/Lexar2T/workbuddy/ because older memory says it is the primary root. Fix: treat all old WorkBuddy path memory as historical; use /Volumes/Lexar2T/鲸锐体育/ for business and /Volumes/Lexar2T/AI协作/ for AI workspace artifacts.
- Symptom: an AI tool recreates /Volumes/Lexar2T/vs code/ as a scratch area. Fix: refuse that path and use /Volumes/Lexar2T/AI协作/暂存/ or the correct business bucket instead.

# Task Group: global-profile / legacy-app-memory-merge

scope: Consolidated stable identity, communication preferences, business context, and operational boundaries imported from the prior WorkBuddy/OpenClaw/Hermes app memories into Codex.
applies_to: all future Codex sessions for this user; reuse_rule=reuse for user-facing collaboration style, Jingrui Sports business context, deliverable placement, secret handling, and production-system safety; re-check time-sensitive business numbers, staff rosters, pricing, and live service status before treating them as current.

## Task 1: Merge legacy WorkBuddy/OpenClaw/Hermes memory into Codex, success

### source_files

- `/Users/sardguo/.workbuddy/IDENTITY.md`
- `/Users/sardguo/.workbuddy/memory/e11a32a6-e47c-4905-8182-b49b3a04e170_memory.md`
- `/Users/sardguo/.openclaw/workspace/IDENTITY.md`
- `/Users/sardguo/.openclaw/workspace/MEMORY.md`
- `/Users/sardguo/.hermes/memories/USER.md`
- Existing Codex memory files under `/Users/sardguo/.codex/memories/`

### keywords

- 郭仲奇, 鲸锐体育, WorkBuddy, OpenClaw, Hermes, Lexar2T, 中文, 简洁直接, 结果导向, 运营管理, 青少年体培, 日报系统, 小麦API, NYBO, 私域运营, 企业微信

## Stable user identity and business context

- User name: 郭仲奇; local/account handle often appears as `sardguo`.
- Preferred address from older memory: “老板”; avoid overusing the full name in ordinary conversation.
- Role: senior operator / legal representative / general manager context for 宁夏光耀集团·鲸锐体育运动有限公司 / 鲸锐体育, focused on youth sports training, especially small basketball.
- Business scope includes multi-campus operations, course sales, private-domain/community operations, NYBO/event operations, new media/content growth, compensation/attendance systems, and internal digitization.
- Jingrui Sports operates around 8 campuses in the current stable context: 一中、二中、吴忠、阅海、实验二小、湖畔、十二小、中海环宇. Older memories mention 十七小, but later memory says 十七小/极速游隼 was closed or merged into 中海环宇/二中; verify the latest roster before acting.
- The user manages substantial parent/community operations and is migrating from personal WeChat-heavy workflows toward enterprise WeChat where appropriate.
- The business data/source-of-truth filesystem is centered on `/Volumes/Lexar2T/workbuddy/`, especially `鲸锐体育数据`, `技术系统`, `篮球`, `篮球/营销战役团队`, and `文档/目录治理`.

## Collaboration preferences

- Use Chinese by default for conversation, files, reports, UI copy, and business deliverables unless the user explicitly asks otherwise.
- Be concise, direct, conclusion-first, and execution-oriented. The user dislikes unnecessary process narration and repeated confirmation loops.
- When the user says “ok，干吧”, “继续”, “补齐”, “执行吧”, or gives similarly direct permission, proceed end-to-end with implementation, verification, and delivery instead of extending discussion.
- The user often states what outcome is wanted rather than implementation details; infer reasonable implementation steps from local context and execute.
- Do not ask confirmation questions when the answer can be safely inferred. Ask only when ambiguity could cause real business, production, destructive, or credential risk.
- For complex business analysis, the user values structure and operational detail, but still wants the answer to lead with the practical conclusion.
- If the same error repeats, stop and change approach instead of trying the identical failing route again.

## Delivery and storage preferences

- Default generated deliverables to `/Volumes/Lexar2T/workbuddy/`, organized by existing content buckets, instead of scattering files in `Documents/Codex` or the desktop.
- For strategy, reports, checklists, reviews, plans, migration records, and similar shareable outputs, provide a directly viewable artifact such as HTML/PDF/PNG/SVG. Markdown can exist as source or backup but should not be the only deliverable.
- Preserve final business artifacts, rendered media, verified samples, reusable source code, and official-looking records. Treat dependency trees, caches, temporary screenshots, audio chunks, and one-off generation scripts as cleanup candidates when the user asks to remove useless generated files.

## Operational systems and boundaries

- Jingrui daily-report production family is on Tencent Cloud server `81.70.174.77`, with current V2 source of truth under `/opt/jingrui-daily-v2` and main port `8898`; verify live status before relying on old notes.
- Current daily-report V2 uses SQLite-backed `app.py`, `daily-report.service`, role pages, `summary.html`, `export.html`, and related `/api/*` endpoints. Older notes that describe the original Python HTTPServer should be treated as historical unless reconfirmed.
- For production changes, use local/staging checks first when feasible, make timestamped backups, deploy narrowly, and verify live pages plus `/health/deep`.
- For daily-report UI or field-semantics changes, check all affected role pages and derived displays, not just the first edited file.
- Xiaomai API use should follow live-verified rules: `requests.post(..., json=params)`, RSA2 signed sorted params excluding `sign`, pagination via `current/size`, order date filters via `createStart/createEnd`, and hour-cost filters via `checkedDateStart/checkedDateEnd`.
- Treat Xiaomai lesson-stock views as estimated/reconciliation口径 unless a trustworthy official balance field is verified live.
- Keep Xiaomai integrations read-only unless the user explicitly requests a write path and the risk has been reviewed.
- Automations are welcome when high-value and low-risk; destructive cleanup, secret-touching work, production mutations, and broad self-modification should require extra care or confirmation.

## Sensitive data handling

- Legacy memory files contain API keys, gateway tokens, and other secrets. Do not copy secret values into summaries, reports, memory files, terminal output, or deliverables.
- When secret setup is needed, prefer keychain-backed or permission-restricted storage and validate by presence/length/downstream success rather than echoing values.
- It is acceptable to remember that credentials exist in legacy sources or secure production paths, but not their literal values.

## Stable business facts imported from legacy memory

- Course/product memory from older sources: ordinary classes and champion/competition-style classes have distinct pricing/lesson assumptions; older stable notes mention 普通班84元/节、冠军班100元/节、8人成班. Verify current price sheets before producing customer-facing material.
- Sales policy history includes a move away from 课次卡 toward 时效卡 around 2026-04-25 because of lesson-liability pressure. Verify current policy before quoting externally.
- Teaching supervisor compensation reform from older memory: effective around 2026-05-01, cancelled individual lesson fees and changed to area lesson-consumption amount times 2% commission. Verify before payroll use.
- Payroll automation context spans DingTalk attendance, daily-report data, social insurance/provident-fund data, and unresolved marketing commission/other reward rules; do not finalize payroll without confirming those rules.
- NYBO/event and marketing content are recurring business areas; related materials often live under `/Volumes/Lexar2T/workbuddy/篮球/` and marketing-campaign buckets.

## Conflicts and freshness notes

- Older memory said “不生成 md 文件，优先 Word”; newer Codex instructions clarify: for structured deliverables, do not deliver only Markdown and provide HTML/PDF/PNG/SVG or other browser-friendly artifacts. Preserve the newer broader rule.
- Older daily-report notes describe `Python HTTPServer` and a token-bearing legacy setup; newer memory says V2 under `/opt/jingrui-daily-v2` is current. Treat legacy details as migration history.
- Older campus lists mention `17小/十七小`; newer memory says relevant campus data moved/merged. Verify current campus roster and people data before acting.
- Older memory has some direct personal facts; use them only when relevant to the user's request, and avoid surfacing private details unnecessarily.

# Task Group: lexar2t-workbuddy / codex-output-governance

scope: Lexar2T/workbuddy directory governance for Codex deliverables, including where outputs should live, how to bucket them, and how to clean generated junk without deleting final artifacts.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-18/lexar2t-workbuddy; reuse_rule=reuse for Lexar2T/workbuddy migration, cleanup, and file-placement tasks in the same external-drive environment; re-check actual directory contents before deleting or moving files because specific artifacts are time-sensitive.

## Task 1: Migrate scattered Codex outputs into Lexar2T/workbuddy, success

### rollout_summary_files

- rollout_summaries/2026-05-18T02-44-16-Bqya-lexar2t_workbuddy_file_migration_and_cleanup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-18/lexar2t-workbuddy, rollout_path=/Users/sardguo/.codex/sessions/2026/05/18/rollout-2026-05-18T10-44-16-019e38f8-48c6-7d83-bbf7-adad811e95a6.jsonl, updated_at=2026-05-18T03:01:49+00:00, thread_id=019e38f8-48c6-7d83-bbf7-adad811e95a6, moved scattered Codex outputs into content buckets under `/Volumes/Lexar2T/workbuddy` and preserved prior-chat deliverables)

### keywords

- Lexar2T, workbuddy, directory governance, migration, cleanup, Documents/Codex, Codex产出, 目录治理, Remotion, node_modules, Too many levels of symbolic links, 鲸锐体育成交型内容营销课程汇报.html

## Task 2: Delete low-value generated files and keep only reusable artifacts, success

### rollout_summary_files

- rollout_summaries/2026-05-18T02-44-16-Bqya-lexar2t_workbuddy_file_migration_and_cleanup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-18/lexar2t-workbuddy, rollout_path=/Users/sardguo/.codex/sessions/2026/05/18/rollout-2026-05-18T10-44-16-019e38f8-48c6-7d83-bbf7-adad811e95a6.jsonl, updated_at=2026-05-18T03:01:49+00:00, thread_id=019e38f8-48c6-7d83-bbf7-adad811e95a6, removed obvious generated junk and one-off scripts while preserving final HTML, verification data, and rendered media)

### keywords

- asr-venv, pdf-venv, node_modules, __pycache__, .pyc, .DS_Store, ui-check, audio_chunks, check-*.png, xiaomai_verify_output, Codex产出清理报告.html, one-off generation scripts

## User preferences

- when the user said “以后你输出的所有文件，全部存放到Lexar2T这个外置硬盘里，然后按照目录按照需求按照内容分好文件夹” -> default future deliverables to `/Volumes/Lexar2T/workbuddy` and bucket them by content instead of leaving them in `Documents/Codex` [Task 1]
- when the user said “你可以参考一下workbuddy的文件夹，不要到处乱放” -> follow existing `workbuddy` folder conventions before inventing new top-level buckets or ad hoc archive paths [Task 1]
- when the user later asked where an older generated HTML went and whether it had been整理了 -> treat prior-chat artifacts as part of the cleanup/migration scope, not only files created in the current turn [Task 1]
- when asking for cleanup, the user said “把那些无用的文件，产出多余的脚本一类的列个单子给我，该删掉的就删掉吧” -> classify obvious junk vs keep-worthy artifacts, then delete the rebuildable/process-only set instead of stopping at inventory [Task 2]
- when the user framed the cleanup target as “无用的文件” and “多余的脚本” -> keep final HTML/MD/data/media outputs unless they are clearly disposable, but remove caches, deps, screenshots, and one-off generation scripts by default [Task 2]

## Reusable knowledge

- The effective Lexar2T/workbuddy bucket pattern here was: business data under `鲸锐体育数据`, code/system docs under `技术系统`, content/marketing assets under `篮球/营销战役团队`, and governance records under `文档/目录治理` [Task 1]
- A browser-openable migration record was created at `/Volumes/Lexar2T/workbuddy/文档/目录治理/Codex迁移记录/2026-05-18/Codex产出文件迁移记录.html`, and the corresponding cleanup report was written to `/Volumes/Lexar2T/workbuddy/文档/目录治理/Codex迁移记录/2026-05-18/Codex产出清理报告.html` [Task 1][Task 2]
- The specific older HTML the user cared about was preserved under `/Volumes/Lexar2T/workbuddy/篮球/营销战役团队/Codex产出/2026-05-15-成交型内容营销课程/鲸锐体育成交型内容营销课程汇报.html` [Task 1]
- The Remotion archive was worth keeping as source + outputs under `篮球/营销战役团队/Codex产出/2026-05-17-短视频Remotion项目/jingrui-15s`, but not its dependency tree [Task 1][Task 2]
- Safe-to-delete classes validated in this workflow were `asr-venv`, `pdf-venv`, `node_modules`, `__pycache__`, `*.pyc`, `.DS_Store`, `ui-check`, `audio_chunks`, `check-*.png`, `.git` inside the archive, and one-off generation/transcription scripts such as `add_ai_voice_bgm.py`, `make_jingrui_first_video.py`, `md_to_html.py`, `remake_jingrui_*.py`, `tencent_asr_chunks.py`, and `transcribe_faster.py` [Task 2]
- Keep these classes unless the user says otherwise: final HTML/MD reports, reusable source code, Xiaomai verification samples such as `verified_xiaomai_client.py`, and rendered media under `out/` [Task 2]

## Failures and how to do differently

- Symptom: cross-volume move of a large project fails with `Too many levels of symbolic links`. Cause: `node_modules` symlinks do not survive a naive archive/move cleanly. Fix: sync the project without `node_modules` and keep only source/material/output in the Lexar2T archive [Task 1]
- Symptom: a full migration drags in large runtime-only baggage. Cause: rebuildable dependency trees and caches were not excluded up front. Fix: explicitly exclude dependency folders and other process-only artifacts before the move [Task 1][Task 2]
- Symptom: duplicate Xiaomai verification samples look safe to delete but may not match exactly. Cause: deleting a whole directory before checking file parity. Fix: compare the contents first, move only the verified matching `xiaomai_verify_output` set, then delete the duplicate copy [Task 2]
- Symptom: large cleanup commands are hard to trust. Cause: dependency removal, cache pruning, and script cleanup were bundled together. Fix: split deletes into targeted classes so each cleanup step can be verified independently [Task 2]

# Task Group: ppt-skill-guizang-ppt-skill / kdocs-skill-installation

scope: Direct Codex skill installation requests in the local user environment, especially zip-delivered skills that also require CLI setup, auth, and secret-safe verification.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-18/ppt-skill-guizang-ppt-skill; reuse_rule=reuse for similar `install this Codex skill` tasks in the same `~/.codex/skills` and local CLI environment; re-check skill source, installed paths, CLI version, and auth method because upstream packages can change over time.

## Task 1: Install kdocs skill from zip, upgrade CLI, and configure token auth, success

### rollout_summary_files

- rollout_summaries/2026-05-18T06-46-08-Yjcr-install_kdocs_skill_and_token_auth.md (cwd=/Users/sardguo/Documents/Codex/2026-05-18/ppt-skill-guizang-ppt-skill, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-18T14-46-08-019e39d5-ba22-7a52-b3a6-6e54fe82646f.jsonl, updated_at=2026-05-19T05:28:27+00:00, thread_id=019e39d5-ba22-7a52-b3a6-6e54fe82646f, installed the official kdocs skill from a zip, upgraded `kdocs-cli`, and configured keychain-backed token auth)

### keywords

- kdocs, kdocs-cli, ~/.codex/skills/kdocs, scripts/setup.sh, skill installation, zip, windows-path separators, auth set-token, system keychain, KINGSOFT_DOCS_TOKEN, ~/.local/bin, macOS

## User preferences

- when the user asked to “download zip pack and unzip, help me install this skill, then set environment variable `KINGSOFT_DOCS_TOKEN = ...`” -> for similar skill requests, execute the install directly, but treat the token as sensitive and avoid echoing it in command output or summaries [Task 1]
- when the user provided a direct zip URL instead of a repo path -> do not assume GitHub-based installation; handle zip-based skill bundles as a first-class path [Task 1]

## Reusable knowledge

- The installed skill bundle came from `https://wpsai.wpscdn.cn/skillhub/pro/v2.4.14/kdocs.zip` and unpacked into `/Users/sardguo/.codex/skills/kdocs` with `SKILL.md`, `references/`, and `scripts/setup.sh` [Task 1]
- `bash /Users/sardguo/.codex/skills/kdocs/scripts/setup.sh` upgraded the local `kdocs-cli` from `2.4.10` to `2.4.14` and installed the binary into `/Users/sardguo/.local/bin/kdocs-cli` [Task 1]
- On this machine, `~/.local/bin` is already on `PATH`, so the upgraded CLI was immediately usable as `kdocs-cli` [Task 1]
- `kdocs-cli auth set-token` is the right persistence path for `KINGSOFT_DOCS_TOKEN`; `kdocs-cli auth status` then reports `authenticated: true` with `source: system keychain` [Task 1]
- The rollout also added `/Users/sardguo/.zshenv` logic that reads `KINGSOFT_DOCS_TOKEN` from the macOS Keychain via `security find-generic-password -a "$USER" -s KINGSOFT_DOCS_TOKEN -w`, which avoids hardcoding the secret in plaintext shell config [Task 1]

## Failures and how to do differently

- Symptom: `unzip` warns that the archive uses backslashes as path separators. Cause: the upstream zip was created with Windows-style path separators. Fix: inspect the extracted tree before assuming failure; in this rollout the extracted `kdocs/` directory was usable as-is [Task 1]
- Symptom: token setup works but leaks into shell history or logs. Cause: the secret is passed through echoed commands or stored directly in config. Fix: keep token handling keychain-backed, avoid printing the token, and do not persist it in plaintext files [Task 1]

# Task Group: 8-2759-25-8-12-api / xiaomai-dashboard-inventory-estimate

scope: Read-only Xiaomai operations-dashboard inventory estimates, sync/import behavior, and live deploy verification for the Jingrui daily-report production family.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-17/8-2759-25-8-12-api; reuse_rule=reuse for the same Xiaomai dashboard and `/opt/jingrui-daily-v2` production family when the task is inventory visibility, read-only reconciliation, or sync/deploy verification; re-verify live API fields, timers, and balance semantics before treating estimate details as current.

## Task 1: Add read-only inventory estimate to the Xiaomai dashboard, success

### rollout_summary_files

- rollout_summaries/2026-05-16T16-45-23-cxc5-xiaomai_inventory_estimate_dashboard.md (cwd=/Users/sardguo/Documents/Codex/2026-05-17/8-2759-25-8-12-api, rollout_path=/Users/sardguo/.codex/sessions/2026/05/17/rollout-2026-05-17T00-45-23-019e31ad-a2d8-7fb0-88ad-b0567713e681.jsonl, updated_at=2026-05-17T06:26:53+00:00, thread_id=019e31ad-a2d8-7fb0-88ad-b0567713e681, added live inventory cards, campus stock bars, risk details, and unmatched-order visibility without turning Xiaomai into a write path)

### keywords

- xiaomai_dashboard, xiaomai_dashboard.html, inventory estimate, lesson stock, read-only reconciliation, xiaomai_sync.py, /api/xiaomai/dashboard, /api/xiaomai/status, estimated_remaining_lessons, ledger_consumed_lessons, unknown_order_amount, jingrui-xiaomai-sync.timer, 估算口径

## User preferences

- when the user asked “我能直观的看到我的库存课时情况吗？” -> default to putting inventory / lesson-stock visibility directly on the main Xiaomai operations surface instead of leaving it in logs, APIs, or a separate explanation [Task 1]
- when the user asked “你来试一下，加到小麦经营中台页面里，我看看” -> prefer embedding new Xiaomai operational visibility into the existing dashboard flow rather than creating a detached report page first [Task 1]
- when the user accepted that the page should explicitly say it is “估算口径” rather than an official balance -> future stock views should be labeled as reconciliation / estimate unless a true Xiaomai remaining-balance field is verified live [Task 1]
- when the Jingrui internal SaaS rollout note set the implementation order to “1. Student profiles grouped clearly by campus. 2. Inventory/lesson balance estimate. 3. Historical supplement/manual adjustment items later.” -> sequence similar dashboard expansions in that order instead of front-loading manual-adjustment history [Task 1][ad-hoc note]
- when the Jingrui internal SaaS rollout note said “Build and verify locally first” and “Only touch the production server after local checks pass” -> default similar Xiaomai/dashboard changes to a local-first validation path before editing `/opt/jingrui-daily-v2` [Task 1][ad-hoc note]

## Reusable knowledge

- The relevant live production family is the Jingrui daily-report app at `/opt/jingrui-daily-v2` on `81.70.174.77:8898`, and the new dashboard page is served by the same static-file mechanism as the rest of the app [Task 1]
- Related skill: skills/jingrui-xiaomai-api-validation/SKILL.md [Task 1]
- The synced Xiaomai data available in production did not expose a trustworthy direct purchased-lessons or remaining-balance field, so the first usable stock view had to be a reconciliation estimate derived from matched order net amount / lesson unit price minus matched consumed lessons [Task 1]
- The Jingrui internal SaaS rollout note added an extra business caveat for this estimate: early Xiaomai usage missed many赠课 and `168元8节`引流课包 records, so inventory visibility should stay on an estimated / conservative口径 and should not present Xiaomai official inventory as unquestioned truth [Task 1][ad-hoc note]
- The new `/api/xiaomai/dashboard` payload exposes inventory totals plus `by_campus`, `risk_details`, and `unknown_orders`; the key totals are `estimated_purchased_lessons`, `consumed_lessons`, `ledger_consumed_lessons`, `estimated_remaining_lessons`, and `unknown_order_amount` [Task 1]
- Keep the sync path read-only. `xiaomai_sync.py` imports only into local SQLite tables (`xiaomai_students`, `xiaomai_classes`, `xiaomai_courses`, `xiaomai_roll_calls`, `xiaomai_hour_costs`, `xiaomai_trades`, `xiaomai_sync_runs`) and blocks Xiaomai write methods through a `WRITE_METHODS` denylist [Task 1]
- Verified Xiaomai rules reused here stayed consistent with earlier API validation: use `requests.post(..., json=params)`, `current/size`, `createStart/createEnd` for trades, `checkedDateStart/checkedDateEnd` when narrowing hour-cost syncs, and do not use old paging names like `pageNo/pageSize` [Task 1]
- Sensitive Xiaomai configuration belongs server-side in `/opt/jingrui-daily-v2/secure/xiaomaiapi_config.json` with `600` permissions; do not move credentials into HTML or client-side JavaScript [Task 1]
- Production deploy/verification reused the existing script family `tools/deploy_jingrui_daily.sh`, then checked `/health/deep`, sync status, timer state, and live API payloads after the deploy [Task 1]

## Failures and how to do differently

- Symptom: inventory totals look inflated or internally inconsistent. Cause: total hour-cost consumption was mixed into the stock estimate. Fix: keep `ledger_consumed_lessons` separate from estimated matched `consumed_lessons`, and compute `estimated_remaining_lessons` only from the matched estimate path [Task 1]
- Symptom: campus stock sections duplicate or fragment campuses. Cause: Xiaomai uses short names like `一中`, `12小`, `17小` while the daily-report system uses normalized campus names like `一中校区`, `十二小校区`, `中海环宇校区`. Fix: normalize Xiaomai campus names before saving and summarizing [Task 1]
- Symptom: a stock view appears more authoritative than it really is. Cause: the UI hides uncertainty and unmatched-order gaps. Fix: label the view as `估算口径，正式余额以小麦为准` and surface unmatched order amount plus low/negative stock risk details explicitly [Task 1]
- Symptom: a production rollout becomes hard to unwind or is pushed before the estimate logic is trusted. Cause: server edits happened before local validation or without a time-specific rollback point. Fix: build and verify locally first, then deploy with timestamped rollback releases / system backups so the user can request rollback to a specific time [Task 1][ad-hoc note]
- Symptom: shell verification of the live API response fails unexpectedly. Cause: `curl | python <<PY` consumed stdin incorrectly. Fix: save the JSON response to a temp file first, then parse it with Python or another parser [Task 1]

# Task Group: new-chat-3 / cloud-production-daily-report-ui

scope: Cloud-hosted Jingrui daily-report UI changes on the live server, especially role-page field changes, realtime summary behavior, export-page separation, and post-edit live verification.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-16/new-chat-3; reuse_rule=reuse for the same production daily-report deployment family on `81.70.174.77` and nearby UI/HTML edits under `/opt/jingrui-daily-v2`; verify live server state, tokens, and page contents before treating details as current.

## Task 1: Split new-sign and renewal inputs on production pages without adding new target metrics, success

### rollout_summary_files

- rollout_summaries/2026-05-16T02-33-18-UMDH-jingrui_daily_report_cloud_ui_auto_refresh_export_split.md (cwd=/Users/sardguo/Documents/Codex/2026-05-16/new-chat-3, rollout_path=/Users/sardguo/.codex/sessions/2026/05/16/rollout-2026-05-16T10-33-18-019e2ea1-88c7-74f0-bdf2-2cf33e7554fd.jsonl, updated_at=2026-05-16T16:27:04+00:00, thread_id=019e2ea1-88c7-74f0-bdf2-2cf33e7554fd, split new-sign/renewal inputs across principal, coach, and consult pages while keeping targets unchanged)

### keywords

- 81.70.174.77, /opt/jingrui-daily-v2, principal_feishu.html, coach_feishu.html, consult_feishu.html, new_amt, renew_amt, renew_num, renew_revenue, payload_json, no target completion rate

## Task 2: Turn the main summary page into a realtime dashboard and move manual query/export into `export.html`, success

### rollout_summary_files

- rollout_summaries/2026-05-16T02-33-18-UMDH-jingrui_daily_report_cloud_ui_auto_refresh_export_split.md (cwd=/Users/sardguo/Documents/Codex/2026-05-16/new-chat-3, rollout_path=/Users/sardguo/.codex/sessions/2026/05/16/rollout-2026-05-16T10-33-18-019e2ea1-88c7-74f0-bdf2-2cf33e7554fd.jsonl, updated_at=2026-05-16T16:27:04+00:00, thread_id=019e2ea1-88c7-74f0-bdf2-2cf33e7554fd, separated realtime dashboard behavior from manual date-range export)

### keywords

- summary.html, export.html, auto-refresh, setInterval(loadData, 30000), 实时查看今天当前提报结果, 自动刷新中, startDate, endDate, 导出Excel, manual query

## Task 3: Use cloud production as the source of truth and verify all role pages live, success

### rollout_summary_files

- rollout_summaries/2026-05-16T02-33-18-UMDH-jingrui_daily_report_cloud_ui_auto_refresh_export_split.md (cwd=/Users/sardguo/Documents/Codex/2026-05-16/new-chat-3, rollout_path=/Users/sardguo/.codex/sessions/2026/05/16/rollout-2026-05-16T10-33-18-019e2ea1-88c7-74f0-bdf2-2cf33e7554fd.jsonl, updated_at=2026-05-16T16:27:04+00:00, thread_id=019e2ea1-88c7-74f0-bdf2-2cf33e7554fd, reinforced cloud-first verification and consult-page coverage)

### keywords

- root@81.70.174.77, /opt/jingrui-daily-v2/html, curl -I, /health/deep, cp <file> <file>.bak.<timestamp>, scp, consult page coverage, cloud-first

## User preferences

- when changing the daily-report system, the user said “你把我的日报系统部署在云端服务器，这事不要让我再跟你强调” and “云端不是你给我部署上去的吗？” -> treat cloud production on `81.70.174.77` as the default source of truth and do not start with local filesystem searches [Task 1][Task 3]
- when the user said “提报页新增 新签、续费 分开填写入口，但暂不做目标设置” -> add split input fields, but do not add new target settings or new completion-rate KPIs unless the user explicitly asks for them [Task 1]
- when the user asked “顾问的提报页面呢？没检查吗？” -> after similar UI changes, explicitly verify every role page and derived display, not just the first page touched [Task 1][Task 3]
- when the user asked “我的日报汇总页面能否实时的自动刷新当前提报结果，而不用我每次手动查询？只有在导出页面才设置手动查询” -> default the main summary surface to a realtime dashboard and isolate manual date-range querying/export into a separate flow [Task 2]

## Reusable knowledge

- The live production daily-report UI is served from `/opt/jingrui-daily-v2/html/` on `81.70.174.77:8898`; related HTML surfaces include `summary.html`, `export.html`, `principal_feishu.html`, `coach_feishu.html`, and `consult_feishu.html` [Task 1][Task 2][Task 3]
- `app.py` stores report payloads as JSON in SQLite via `payload_json`, and the numeric-field whitelist already supported fields such as `new_amt`, `renew_amt`, `renew_num`, and `renew_revenue`; this rollout did not require a schema migration for those UI additions [Task 1][Task 3]
- `principal_feishu.html` was updated to include `新签营收`, `续费营收`, and `续费人数` while keeping total revenue as the official total; `coach_feishu.html` gained `续费营收`; `consult_feishu.html` already had split inputs and mainly needed derived goal-card wording changed [Task 1]
- `summary.html` is now the live “经营台” for today’s submissions, with `setInterval(loadData, 30000)`, a recent-update status, campus filtering, and a manual refresh button; `export.html` carries `startDate`, `endDate`, quick date shortcuts, and CSV export for manual history queries [Task 2]
- The campus goal table and top summary cards no longer show `新签卡完成率` or `新签营收完成率`; new-sign metrics are shown as actual values with `不设目标`, and renewal revenue is surfaced separately in detail/export flows [Task 1][Task 2]
- Safe deployment pattern validated here: back up live HTML files with timestamped `.bak.<timestamp>` copies, patch locally, `scp` back to the server, then verify with `curl -I`, content grep on live pages, and `/health/deep` [Task 3]

## Failures and how to do differently

- Symptom: the role page looks structurally correct but still violates the requested business rule. Cause: only the input fields were checked, not the derived goal/summary text. Fix: verify both inputs and derived UI text on every role page, especially `consult_feishu.html`, before concluding the change is done [Task 1][Task 3]
- Symptom: summary-page cleanup appears complete but old target-completion language still leaks through. Cause: only obvious table headers were changed. Fix: search both visible headers/cards and supporting detail/export strings for the old phrasing [Task 1]
- Symptom: the realtime dashboard still carries manual-query behavior or dead helper code after the export split. Cause: functionality was moved conceptually but not fully separated in code. Fix: remove orphaned functions like `setRange`/`exportData` from the realtime page and keep `summary.html` vs `export.html` responsibilities distinct [Task 2]
- Symptom: production UI work gets derailed by unrelated environment setup. Cause: bundling heavy side work into a focused cloud-page edit. Fix: keep production UI changes narrow unless the extra setup is necessary for the rollout itself [Task 3]

# Task Group: new-chat / codex-skills-and-automation

scope: Codex capability growth, local tool setup, and guarded automations for Jingrui Sports workflows under the 2026-05-12 new-chat workspace.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat; reuse_rule=reuse for Codex skill installation, local venv/tool setup, and automation design patterns tied to the same user environment; re-check secrets, installed paths, and time-sensitive automation state before acting.

## Task 1: Migrate and install reusable WorkBuddy capabilities, success

### rollout_summary_files

- rollout_summaries/2026-05-12T01-45-51-uup0-workbuddy_skill_growth_xiaomai_api_automation_setup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T09-45-51-019e19dc-a522-7272-af6f-a6aaa7c5fd76.jsonl, updated_at=2026-05-15T03:46:04+00:00, thread_id=019e19dc-a522-7272-af6f-a6aaa7c5fd76, installed WorkBuddy-derived skills and filled Codex capability gaps)

### keywords

- WorkBuddy, ~/.codex/skills, workbuddy-self-improving, workbuddy-local-data-ai, jingrui-hyperframes-video, spreadsheets, presentations, documents, pdf, Lexar2T

## Task 2: Add browser automation and OpenAI imagegen support, success

### rollout_summary_files

- rollout_summaries/2026-05-12T01-45-51-uup0-workbuddy_skill_growth_xiaomai_api_automation_setup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T09-45-51-019e19dc-a522-7272-af6f-a6aaa7c5fd76.jsonl, updated_at=2026-05-15T03:46:04+00:00, thread_id=019e19dc-a522-7272-af6f-a6aaa7c5fd76, validated venv-based OpenAI/imagegen and browser-use setup)

### keywords

- browser-use, playwright, openai, OPENAI_BASE_URL, OPENAI_API_KEY, ~/.codex/openai-imagegen.env, ~/.codex/venvs/openai-imagegen, ~/.codex/venvs/browser-use, PEP 668

## Task 3: Create durable automations and skill self-growth loop, success

### rollout_summary_files

- rollout_summaries/2026-05-12T01-45-51-uup0-workbuddy_skill_growth_xiaomai_api_automation_setup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T09-45-51-019e19dc-a522-7272-af6f-a6aaa7c5fd76.jsonl, updated_at=2026-05-15T03:46:04+00:00, thread_id=019e19dc-a522-7272-af6f-a6aaa7c5fd76, created daily report, monthly Xiaomai check, and guarded skill self-growth automations)

### keywords

- automation, 鲸锐体育每日经营战报, 小麦API月度核对报表, Codex技能自成长巡检, ACTIVE, low-risk, confirmation, 不要生成视频, 稳定运行 3-7 天后

## User preferences

- when capability gaps are visible, the user asked / corrected: “你可以照搬 workbuddy 的技能来自己为你自己安装技能吗？” -> proactively absorb reusable WorkBuddy capabilities into Codex instead of waiting for repeated prompts [Task 1]
- when a reasonable migration or execution plan is ready, the user said: “ok，干吧” -> default to direct execution rather than extending the discussion phase [Task 1]
- when partial capability coverage exists, the user said: “补齐” and later “继续” -> finish the gap end-to-end and keep iterating when the next step clearly compounds utility [Task 1][Task 2]
- when asking for tool setup, the user’s phrasing was operational: “需要您安装 python，然后 pip install openai…之后配置环境变量 OPENAI_BASE_URL 和 OPENAI_API_KEY” -> do the setup work and validate it, not just describe the steps [Task 2]
- when creating automations, the user asked: “每日经营战报自动化 / 小麦 API 月度核对自动化。先做这两个” and “视频自动化没必要” -> prioritize high-value operational automations and avoid speculative extras by default [Task 3]
- when discussing self-improvement, the user asked: “你能自动的更新你已经安装的技能吗？包括根据我的业务需求来自己丰富自己的技能？” and accepted “按你的建议来” -> automation is welcome if low-risk changes happen automatically and higher-risk changes still ask for confirmation [Task 3]
- when discussing old-system cleanup, the user required the v2 daily report to be “稳定正常准确好用” and kept the rule “稳定运行 3-7 天后，再归档并删除旧系统” -> do not rush cleanup of live systems until the stability window and backups are satisfied [Task 3]
- when the user wants a strategy, analysis, report, or other structured deliverable, the ad-hoc note said: “默认优先提供可直接浏览的 HTML 成品，而不是只给表格、文档入口或纯 Markdown” -> make HTML the default presentation layer for shareable structured outputs unless the task clearly does not fit a webpage [ad-hoc note][Task 3]

## Reusable knowledge

- The user’s business source of truth is heavily centered under `/Volumes/Lexar2T/workbuddy/`, especially `鲸锐体育数据`, `技术系统`, `篮球`, and `文档方案`; future capability work should start there before searching elsewhere [Task 1]
- WorkBuddy-derived skills installed into `~/.codex/skills/` included `workbuddy-self-improving`, `workbuddy-openclaw-memory-migration`, `workbuddy-local-data-ai`, `workbuddy-data-analyst`, `workbuddy-marketing-skills`, `jingrui-hyperframes-video`, and `jingrui-xiaomai-api`; packaged skills `spreadsheets`, `presentations`, and `documents` were copied locally, while `pdf` was already present [Task 1]
- HyperFrames is the chosen path for Jingrui Sports HTML/CSS/GSAP video work; local docs were created in `能力成长/` to anchor repeatable usage [Task 1]
- This macOS environment uses Homebrew-managed Python and rejects naive `pip install --user`; use dedicated virtual environments instead of system Python for tool stacks like OpenAI and browser automation [Task 2]
- The validated OpenAI/imagegen setup used `/Users/sardguo/.codex/venvs/openai-imagegen` plus `/Users/sardguo/.codex/openai-imagegen.env` sourced from `~/.zshrc`; validate secrets by presence/length only and never echo them [Task 2]
- `browser-use` needed both its own venv and a separate `playwright` Python package before real browser control worked; import success alone is not enough [Task 2]
- Active automations created in this workflow were `鲸锐体育每日经营战报`, `小麦API月度核对报表`, and `Codex技能自成长巡检`; the self-growth loop is intentionally limited to low-risk skill/doc enrichment and must not delete skills, expose secrets, edit production scripts, or mutate WorkBuddy’s original skill directory [Task 3]

## Failures and how to do differently

- Symptom: the user says `document` singular while Codex exposes `documents`. Cause: alias mismatch. Fix: map to the canonical skill name and mention the alias once instead of treating it as a missing capability [Task 1]
- Symptom: `browser-use` looks installed but real browsing still fails. Cause: `playwright` Python package/runtime step missing. Fix: after install, test both import and an actual headless launch [Task 2]
- Symptom: secrets may appear in terminal history or echoed prompts during setup. Cause: interactive entry flow echoed sensitive values. Fix: avoid interactive secret reads; write env files directly with protected permissions and never print values back [Task 2]
- Symptom: missing automation UI navigation could look like a blocked workflow. Cause: the app UI did not show an obvious automation left-nav item. Fix: do not assume failure if backend/API automation creation still succeeds [Task 3]
- Symptom: weekly self-growth becomes silent overreach. Cause: the scope between low-risk enrichment and high-risk mutation is not explicit. Fix: keep the hard boundary that automatic runs may add/refresh low-risk skills and docs, but must not delete skills, expose secrets, edit production scripts, or mutate WorkBuddy’s original skill directory without confirmation [Task 3]

# Task Group: new-chat / xiaomai-api-verification

scope: Verified Xiaomai API usage for Jingrui Sports business data, with emphasis on live tests over stale docs or inherited scripts.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat; reuse_rule=reuse for Xiaomai API study, testing, monthly reconciliation, and local-doc-driven debugging in the same business environment; re-verify credentials, endpoints, and date filters with live calls before production use.

## Task 1: Verify Xiaomai API request shape, pagination, and trade filtering, success

### rollout_summary_files

- rollout_summaries/2026-05-12T01-45-51-uup0-workbuddy_skill_growth_xiaomai_api_automation_setup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T09-45-51-019e19dc-a522-7272-af6f-a6aaa7c5fd76.jsonl, updated_at=2026-05-15T03:46:04+00:00, thread_id=019e19dc-a522-7272-af6f-a6aaa7c5fd76, verified live call shape, pagination, and filtering rules)

### keywords

- verified_xiaomai_client.py, requests.post(..., json=params), current/size, createStart, createEnd, RSA2, version=\"\", open.getTradePage, open.getStudentPage

## Task 2: Confirm Xiaomai is useful for monthly reconciliation but not day-level lesson-consumption truth, success

### rollout_summary_files

- rollout_summaries/2026-05-12T01-45-51-uup0-workbuddy_skill_growth_xiaomai_api_automation_setup.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T09-45-51-019e19dc-a522-7272-af6f-a6aaa7c5fd76.jsonl, updated_at=2026-05-15T03:46:04+00:00, thread_id=019e19dc-a522-7272-af6f-a6aaa7c5fd76, clarified business-rule boundaries after live hour-cost testing)

### keywords

- open.getHourCostPage, checkedDate, monthly reconciliation, daily report system, lesson consumption, unreliable class date, Xiaomai API

## User preferences

- when WorkBuddy “总是出问题” on Xiaomai API and the user asked to “你来试试能否学习小麦的 api 调用。学习文档都在外置硬盘…你来学习测试和测试应用一下” -> move from theory to real validation with local docs and live test calls [Task 1][Task 2]
- when the user followed up with “学习测试和测试应用一下” -> show verified implementation behavior, not just doc summaries or proposed call shapes [Task 1]

## Reusable knowledge

- Related skill: skills/jingrui-xiaomai-api-validation/SKILL.md [Task 1][Task 2]
- Verified Xiaomai call shape: use `requests.post(..., json=params)` with `format=json`, `charset=UTF-8`, `version=""`, and RSA2 signing over sorted params excluding `sign` [Task 1]
- Verified pagination: `current/size` works in this environment; `pageNo/pageSize` is unreliable and may fall back to default page sizes [Task 1]
- Verified trade filtering: `createStart/createEnd` in milliseconds is the correct date filter for `open.getTradePage`; `createdAtStart/createdAtEnd` and `handleDateStart/handleDateEnd` were ignored in live tests [Task 1]
- Verified endpoints: `open.getTenantByAppKey`, `open.getStudentPage`, `open.getTradePage`, and `open.getHourCostPage` all returned data [Task 1]
- The stable helper path is `/Users/sardguo/Documents/Codex/2026-05-12/new-chat/xiaomai-api/verified_xiaomai_client.py`; Xiaomai is useful for students, orders/revenue, and monthly reconciliation, but day-level lesson consumption should stay with the daily report system [Task 1][Task 2]

## Failures and how to do differently

- Symptom: local history or inherited scripts disagree on params, timestamps, or filtering fields. Cause: stale assumptions survived in older notes/scripts. Fix: trust the live API result and isolate the verified path in the helper script [Task 1]
- Symptom: `pdftotext` or similar extraction tooling is missing. Cause: the environment did not include the external PDF tool. Fix: rely on the Markdown docs already in Lexar2T plus live calls instead of blocking on PDF extraction [Task 1]
- Symptom: `open.getHourCostPage` appears to solve day-level lesson reporting. Cause: `checkedDate` is not trustworthy as the real class date. Fix: keep Xiaomai for monthly reconciliation and use the daily report system for day-level lesson-consumption truth [Task 2]

# Task Group: new-chat / workbuddy-daily-report-operations

scope: WorkBuddy filesystem cleanup plus Jingrui daily-report production stabilization, cloud migration, and V1 retirement.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat; reuse_rule=reuse for Lexar2T/workbuddy audits and the same Jingrui daily-report deployment family; treat server state, timers, and archived paths as checkout- and time-sensitive and verify them live before acting.

## Task 1: Inventory, dedupe, and reorganize `/Volumes/Lexar2T/workbuddy`, success

### rollout_summary_files

- rollout_summaries/2026-05-12T15-06-23-kOVp-workbuddy_daily_report_v2_cloud_migration_and_v1_retirement.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T23-06-23-019e1cb9-8f25-7963-8916-f22e5f6a5ecf.jsonl, updated_at=2026-05-15T01:06:08+00:00, thread_id=019e1cb9-8f25-7963-8916-f22e5f6a5ecf, inventory, dedupe, and directory governance for Lexar2T/workbuddy)

### keywords

- /Volumes/Lexar2T/workbuddy, 鲸锐体育数据, 技术系统, 报表/日报, 历史报表/2026-04, .DS_Store, 目录治理, node_modules

## Task 2: Migrate the daily report to cloud V2 and add catch-up automation, success

### rollout_summary_files

- rollout_summaries/2026-05-12T15-06-23-kOVp-workbuddy_daily_report_v2_cloud_migration_and_v1_retirement.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T23-06-23-019e1cb9-8f25-7963-8916-f22e5f6a5ecf.jsonl, updated_at=2026-05-15T01:06:08+00:00, thread_id=019e1cb9-8f25-7963-8916-f22e5f6a5ecf, moved production runs off the laptop and onto cloud V2 with catch-up)

### keywords

- daily_report_automation.py, daily_report_catchup.py, systemd, jingrui-daily-report.timer, jingrui-daily-report-catchup.timer, 81.70.174.77, /opt/jingrui-daily-v2, enterprise-wechat, feishu

## Task 3: Retire V1 after V2 stabilization, success

### rollout_summary_files

- rollout_summaries/2026-05-12T15-06-23-kOVp-workbuddy_daily_report_v2_cloud_migration_and_v1_retirement.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/new-chat, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T23-06-23-019e1cb9-8f25-7963-8916-f22e5f6a5ecf.jsonl, updated_at=2026-05-15T01:06:08+00:00, thread_id=019e1cb9-8f25-7963-8916-f22e5f6a5ecf, archived `/opt/daily-report` and left V2 as the only production path)

### keywords

- V1 retirement, /opt/daily-report, /opt/jingrui-daily-v2, backup tar.gz, systemctl disable, archive, no laptop dependency

## User preferences

- when auditing the external drive, the user asked to “完整的读取一下外置硬盘 Lexar2T 的文件目录 尤其是 workbuddy 下的文件” and then wanted “文件优化建议” -> treat filesystem audits as a real inventory plus an execution-ready cleanup plan, not just commentary [Task 1]
- when the user said “按照你的建议去做” after the audit plan -> targeted low-risk cleanup and reorganization can proceed without sub-step-by-sub-step approval once the risk boundary is clear [Task 1]
- when the user said “我打断你一下，你把我的日报系统部署在云端服务器，这事不要让我再跟你强调” -> production changes in this family should be cloud-first, not laptop-first [Task 2]
- when the user focused on whether the old version could be deleted only after V2 stayed “稳定正常准确好用” -> treat stability, backups, and rollback confidence as prerequisites for retirement work [Task 3]

## Reusable knowledge

- `workbuddy` has three useful buckets for audits: business assets under `鲸锐体育数据`, technical code/docs under `技术系统`, and scripts/ops under `脚本` and `运维工具` [Task 1]
- Governance docs for future audits were created under `/Volumes/Lexar2T/workbuddy/README.md`, `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/README.md`, `/Volumes/Lexar2T/workbuddy/鲸锐体育数据/报表/README.md`, and `/Volumes/Lexar2T/workbuddy/文档/目录治理/` [Task 1]
- Duplicate report mirrors under `鲸锐体育数据/报表/历史报表/2026-04/` were safe to delete only after byte-identical verification against active `日报/` copies; `.DS_Store` was safe to remove broadly [Task 1]
- The production chain was moved off the laptop into cloud systemd timers on `81.70.174.77`, with local catch-up support and the live write path centered on `/opt/jingrui-daily-v2` [Task 2]
- The technical doc was updated at `/Volumes/Lexar2T/workbuddy/技术系统/鲸锐体育日报系统_技术文档.md`, and V1 was archived after V2 took over as the only active production path [Task 2][Task 3]

## Failures and how to do differently

- Symptom: early cleanup risks touching the wrong directory or active artifact. Cause: duplicates and directory roles were not fully mapped yet. Fix: inventory first, then delete/move only after directory roles and active paths are understood [Task 1]
- Symptom: command glitches during remote status checks create noise. Cause: mixed cleanup + remote verification in one loose sequence. Fix: keep cleanup in scoped batches and verify remote state with direct `systemctl`, `ssh`, and `curl` checks [Task 1][Task 2]
- Symptom: V1 retirement feels tempting immediately after cutover. Cause: success on day one obscures rollback risk. Fix: preserve backups and wait through the user’s stability window before final retirement steps [Task 3]

# Task Group: files-mentioned-by-the-user-md / daily-report-system-rewrite

scope: Rebuilding the legacy Jingrui daily report service into SQLite-backed V2, cutting production over to port 8898, and keeping the summary page aligned with backend field semantics.
applies_to: cwd=/Users/sardguo/Documents/Codex/2026-05-12/files-mentioned-by-the-user-md; reuse_rule=reuse for the same Jingrui daily-report deployment family and nearby reporting-contract tasks; treat server state, port bindings, tokens, and archived paths as time-sensitive and verify them live before acting.

## Task 1: Rewrite the legacy daily report service into SQLite-backed V2 and cut production over, success

### rollout_summary_files

- rollout_summaries/2026-05-12T00-19-00-veAT-rewrite_migrate_cutover_daily_report_v2.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/files-mentioned-by-the-user-md, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T08-19-00-019e1930-f70d-782d-a7d8-ca6dbfa00d42.jsonl, updated_at=2026-05-12T16:21:33+00:00, thread_id=019e1930-f70d-782d-a7d8-ca6dbfa00d42, rebuilt the legacy server into V2, migrated 606 records, and switched production to the new service)

### keywords

- daily_server.py, SQLite, V2, 8898, 8899, /health, /health/deep, do_HEAD, official_new_cards, campus alias normalization, enterprise-wechat, feishu

## Task 2: Sync `summary.html` to the new reporting contract, success

### rollout_summary_files

- rollout_summaries/2026-05-12T00-19-00-veAT-rewrite_migrate_cutover_daily_report_v2.md (cwd=/Users/sardguo/Documents/Codex/2026-05-12/files-mentioned-by-the-user-md, rollout_path=/Users/sardguo/.codex/archived_sessions/rollout-2026-05-12T08-19-00-019e1930-f70d-782d-a7d8-ca6dbfa00d42.jsonl, updated_at=2026-05-12T16:21:33+00:00, thread_id=019e1930-f70d-782d-a7d8-ca6dbfa00d42, aligned summary calculations with the new consume/revenue semantics)

### keywords

- summary.html, consume_amt, calculateCampusGoals, calculateMonthGoals, updateGoalProgress, new_sign, revenue totals

## User preferences

- when the user asked “还有我的日报汇总页面，是不是也要同步修改？” -> related reporting surfaces should stay consistent whenever backend field semantics change [Task 2]
- when the user’s files pointed to a live business service, they expected a working replacement rather than a local-only prototype -> optimize for real cutover, migration, and verification instead of exploratory rewrites [Task 1]

## Reusable knowledge

- The legacy service used `daily_server.py` + JSON files, while V2 moved to SQLite-backed `app.py` under `/opt/jingrui-daily-v2` and served production on port `8898` after cutover [Task 1]
- The migration normalized campus aliases, excluded one `健康检查` test row, and ended with 606 valid migrated records plus deep-health verification [Task 1]
- `do_HEAD` support mattered for the fill page, and verification included `/health`, `/health/deep`, authenticated `/api/reports`, plus a local automation script check that read from the new port [Task 1]
- `summary.html` had to switch consume totals to `consume_amt` and remove coach `new_sign` from revenue/consume progress calculations to match the new contract [Task 2]

## Failures and how to do differently

- Symptom: the fill page or health checks behave inconsistently even though the server starts. Cause: missing `do_HEAD` support and incomplete HTTP parity with the old service. Fix: verify method support, not just GET success, before cutover [Task 1]
- Symptom: migrated data counts look close but not trustworthy. Cause: campus aliases and test rows were not normalized/excluded consistently. Fix: normalize aliases during migration, track excluded rows explicitly, and verify counts with a dedicated script [Task 1]
- Symptom: `summary.html` still renders but shows wrong totals after backend changes. Cause: old field semantics remained in the UI logic. Fix: audit downstream calculations whenever report fields change and grep for stale uses of `new_sign` and old consume logic [Task 2]

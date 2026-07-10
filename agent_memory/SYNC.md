# 三工具同步真源 · 开任务先读

> **任何 AI（Cursor / Claude / Codex）动手前先读本文件。** 与 `AGENTS.md` 冲突时，以本文件「生产现役」+ `production_deployments.md` 末条为准。

更新时间：**2026-07-10**（由 `bash 脚本/sync_agent_context.sh` 刷新新鲜度表）

---

## 生产现役（勿猜、勿用旧记忆）

| 项 | 值 |
|---|---|
| 服务器 | `81.70.174.77:/opt/jingrui-daily-v2` |
| 端口 | `8898` |
| **Web 承载** | **`daily-report-container.service`**（Podman `jingrui-daily-prod`） |
| **重启** | `systemctl restart daily-report-container` |
| **禁止** | `systemctl restart daily-report`（disabled，会与容器抢端口） |
| 公网 | `https://jrsport.cn/health` |
| 最后只读核验 | **2026-07-10** · Codex 四次复审通过 · health 200 · smoke **10 PASS** · audit failures=[] · `verified_by=Codex` |

详情：`agent_memory/production_deployments.md` 末条 · `暂存/全面状态核对_20260707.html`

---

## 本地记忆指针

| 文件 | 用途 |
|---|---|
| `agent_memory/progress.md` | 当前待办与阶段收尾 |
| `agent_memory/production_deployments.md` | **生产变更审计链**（append-only） |
| `agent_memory/work_log_index.md` | 三端 work_log 末条索引（脚本生成） |
| `02-AI上下文包/cursor-business-context.md` | Cursor 业务速查 |
| `AGENTS.md` | 跨工具规约真源（`02-AI上下文包/AGENTS.md` 由脚本镜像） |

---

## 开任务前（CHECK · 30 秒）

1. 读本文件 + `progress.md` 顶部日期（**超过 3 天**先刷新或跑只读核验）
2. 若涉及生产写：读 `production_deployments.md` **最后 1 条** + 确认用户已批准
3. 若 Codex/Claude 审 Cursor：审 **git diff 或 deployments 末条**，不自审自己写的部署
4. 同一文件不双开：任务未交接前，另一个工具**只读**

---

## 动生产后（MUST · 闭环）

| 步 | 谁做 | 做什么 |
|---|---|---|
| 1 | Cursor（执行手） | 生产备份 → 改文件 → restart container → smoke |
| 2 | Cursor | **`production_deployments.md` 追加 1 行**（见该文件表头模板） |
| 3 | Cursor | **自己的 `work_log.md` 追加**（字段见 AGENTS §6） |
| 4 | Claude 或 Codex | **审核**：对照 deployments 末条跑只读检查（health/smoke/关键 API） |
| 5 | 审核方 | 在 deployments 末条填 `verified_by` / `verify_note` |
| 6 | 任一 | `bash 脚本/sync_agent_context.sh` |
| 7 | 老板或 Cursor | **每周五或每次部署后**：`git add` + `commit`（含 `暂存/*_YYYYMMDD/` 补丁目录） |

**涉及真钱（薪酬/提成/目标库）**：步骤 4 不可跳过；审核须写明「看了什么接口/DB 口径」。

---

## Git 纪律（防「以为做了」）

- **部署补丁**与生产改动同周入库：`暂存/<feature>_YYYYMMDD/` 或 `鲸锐工作台/技术系统/日报系统/patches/`
- **不要**长期堆 100+ 未提交改动；超过 **50 项**先整理 commit 或归档删除
- `progress.md` / `SYNC.md` 在实质任务后**当天**更新，不隔夜

---

## 新鲜度（由 sync 脚本刷新）

见 `work_log_index.md` 底部「新鲜度检查」表。

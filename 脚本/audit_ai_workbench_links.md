# audit_ai_workbench_links.py · 使用说明

> 脚本路径：`脚本/audit_ai_workbench_links.py`  
> **只读扫描**，不修改任何源文件。

---

## 用途

扫描 AI 工作台与 Obsidian 相关 Markdown，发现：

- **断链路径** — 文中绝对路径指向不存在的文件/目录
- **Lexar 旧真源** — 仍把 `/Volumes/Lexar2T/AI协作/` 当真源（排除规约里的「已废弃」说明句）
- **废弃目录引用** — `workbuddy/`、`vs code/` 等历史路径
- **Wiki 坏链** — `[[笔记]]` 在 Vault 内无法解析
- **Frontmatter 提示** — 缺 `title`/`date` 等（信息级）

适用于：整理知识库前摸底、迁移后验收、索引与鲸锐工作台文件是否对齐。

---

## 输入

**无输入文件。** 自动扫描以下根路径下的 `*.md`：

| 扫描根 | 说明 |
|--------|------|
| `AGENTS.md` / `README.md` | 工作区入口 |
| `agent_memory/` | 任务进度与归档（`archive/` 内部分排除） |
| `Obsidian知识库/` | 全部 OB 笔记 |
| `Codex能力建设/` | 能力与交接文档 |
| `00-每日入口/` | 桌面快捷入口 |

识别路径前缀：`~/Desktop/AI工作台`、`~/Desktop/鲸锐工作台`、`/Volumes/Lexar2T/...`

**降噪规则：** `.venv` 不存在不算断链；glob 占位符路径跳过。

---

## 输出目录

默认：`~/Desktop/AI工作台/暂存/AI工作台巡检_YYYYMMDD/`

| 文件 | 内容 |
|------|------|
| `report.html` | 汇总 KPI + 分类明细表（浏览器打开） |
| `broken_paths.csv` | 断链路径（category, severity, file, line, detail, snippet, risk_score） |
| `stale_lexar_refs.csv` | Lexar 旧真源 + 废弃目录命中（未进白名单的） |
| `ignored_refs.csv` | **新增** 被白名单忽略的规约说明句（如 AGENTS.md「禁止 workbuddy」） |
| `obsidian_link_warnings.csv` | Wiki 链接无法解析 |

---

## 运行命令

```bash
cd ~/Desktop/AI工作台

# 默认输出到 暂存/AI工作台巡检_当天/
python3 脚本/audit_ai_workbench_links.py

# 指定输出目录
python3 脚本/audit_ai_workbench_links.py \
  --output-dir 暂存/AI工作台巡检_20260701

open 暂存/AI工作台巡检_$(date +%Y%m%d)/report.html
```

**批量修复（另脚本，会写文件）：**

```bash
python3 脚本/apply_workbench_link_fixes.py   # 见 脚本/README.md
```

---

## 样例

| 项 | 参考值（2026-07-01） |
|----|----------------------|
| 扫描文件 | 180 |
| 断链路径 | 177（大量为鲸锐工作台学习资料未归位） |
| Lexar 旧真源 | 0（已批量修复活跃文档） |
| 废弃目录 | 40（部分为 AGENTS「禁止 workbuddy」说明句） |
| Wiki 告警 | 0 |
| 样例目录 | `暂存/AI工作台巡检_20260701/` |
| 修复摘要 | `暂存/AI工作台巡检_20260701/修复摘要.md` |

---

## 风险边界

- **只读**；本脚本不改 Markdown。
- **白名单：** `AGENTS.md` / `CLAUDE.md` 等规约文件中「禁止 workbuddy、Lexar 历史来源」等说明句写入 `ignored_refs.csv`，不计入废弃目录风险。
- 断链 ≠ 写错：很多是 OB 索引先行、`~/Desktop/鲸锐工作台/` 成品尚未拷回本机。
- `risk_score` 供排序，非自动修复优先级裁决。
- 不扫描 `暂存/` 全量（除非路径出现在被扫 md 的引用里）。

---

## 不能做什么

- ❌ 不能自动修复断链（用 `apply_workbench_link_fixes.py`，且会写文件）
- ❌ 不能扫描生产服务器、不能读 `81.70.174.77` 上的代码
- ❌ 不能判断业务文件「该不该存在」— 只报告磁盘上是否存在
- ❌ 不能替代 `audit_obsidian_vault.py` 的孤立笔记 / 文件名规约检查

---

## 相关

- Obsidian 专项巡检：`脚本/audit_obsidian_vault.md`
- 总索引：`脚本/README.md`
- 验收 Smoke：`暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh`（Tool 2）

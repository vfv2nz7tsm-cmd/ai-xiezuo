# audit_obsidian_vault.py · 使用说明

> 脚本路径：`脚本/audit_obsidian_vault.py`  
> **只读扫描** `Obsidian知识库/`，不修改任何笔记原文。

---

## 用途

Obsidian 知识库**专项**巡检，与工作台断链巡检互补：

| 检查项 | 说明 |
|--------|------|
| **孤立笔记** | 未被任何「索引/首页」类 Wiki 链入的 `.md` |
| **frontmatter** | 缺 `title`、`date` 等规约字段 |
| **标题** | 正文 H1 与 frontmatter `title` 不一致 |
| **文件名** | 带 `_YYYYMMDD` 等日期后缀（违反 OB 命名规约） |
| **成品路径断链** | 笔记内 `~/Desktop/...` 绝对路径不存在 |

适用于：OB 整理周会、新笔记接入索引、图谱卡片命名治理。

---

## 输入

**无输入文件。** 仅遍历：

`~/Desktop/AI工作台/Obsidian知识库/**/*.md`

**索引发现：** 文件名或路径含 `索引`、`首页`、`业务记忆总索引`、`文件清理审计表`、`资料确认工作台` 的笔记视为索引页，用于计算「已接入索引」集合。

---

## 输出目录

默认：`~/Desktop/AI工作台/暂存/Obsidian巡检_YYYYMMDD/`

| 文件 | 内容 |
|------|------|
| `report.html` | KPI、按类别统计、明细前 300 条 |
| `findings.csv` | 全量 findings（category, severity, note, line, detail, snippet） |

**findings.category 常见值：** `orphan` · `broken_path` · `frontmatter` · `title` · `filename` · `read_error`

---

## 运行命令

```bash
cd ~/Desktop/AI工作台

python3 脚本/audit_obsidian_vault.py

python3 脚本/audit_obsidian_vault.py \
  --output-dir 暂存/Obsidian巡检_20260701

open 暂存/Obsidian巡检_$(date +%Y%m%d)/report.html
```

---

## 样例

| 项 | 参考值（2026-07-01） |
|----|----------------------|
| 笔记总数 | 134 |
| 孤立笔记 | 2（如 Lexar 留档、历史验收清单） |
| 断链路径 | 150（含表格截断、占位符 `YYYYMMDD` 误报） |
| 规范问题 | 48（frontmatter / 文件名日期后缀） |
| 样例目录 | `暂存/Obsidian巡检_20260701/` |

---

## 风险边界

- **只读**；不自动改笔记、不改索引表。
- 孤立笔记可能是**故意留档**，需人工判断是否挂索引。
- 断链含误报：`.venv`、表格内截断路径、`YYYYMMDD` 占位符、权威 xlsx 路径变更。
- 与 `audit_ai_workbench_links.py` 断链有重叠，但本脚本额外覆盖 OB 规约与孤立性。

---

## 不能做什么

- ❌ 不能自动把孤立笔记挂进 `首页.md` 或业务索引
- ❌ 不能批量重命名笔记（文件名日期后缀须人工或另写脚本）
- ❌ 不能扫描 `agent_memory/`、`Codex能力建设/`（用工作台断链巡检）
- ❌ 不能访问生产、不能同步 OB 到云端

---

## 相关

- 工作台断链巡检：`脚本/audit_ai_workbench_links.md`
- OB 命名规约：`记忆备份/claude-memory-2026-05-23/obsidian_vault_rules.md`
- 总索引：`脚本/README.md`

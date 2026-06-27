---
title: karpathy-mindset skill
type: note
tags:
  - 工作日志与提示词
---

# karpathy-mindset skill

**创建日期：** 2026-05-27
**Codex 同步日期：** 2026-05-28
**来源：** Claude Code 会话，sardguo 需求
**成品路径：**
- Claude Code：`~/.claude/skills/karpathy-mindset/SKILL.md`
- Codex：`~/.codex/skills/karpathy-mindset/SKILL.md`

---

## 一句话结论

把 Karpathy 公开发言里关于 LLM/AI 不确定性任务的方法论，结构化为 4 条心法，供 Claude Code 和 Codex 在 AI 相关任务时触发使用。

---

## 4 条心法

- **A · Context engineering 优先**：窗口预算、噪声盘点、位置敏感性，优先于 prompt 调参
- **C · 几个九可靠性框架**：当前 ~[X] 个九 / 目标 ~[Y] 个九 / 补差距代价 / 兜底策略
- **D · Spec-as-code**：prompt 入仓库、走 review、版本号、配套 eval
- **F · Eval-first**：没 eval 不优化，至少 20 条样本起步

---

## 触发条件

**触发：** 纯 LLM 任务（anthropic/openai/langchain/prompt/eval/agent）；带 AI 不确定性的任务（OCR/分类/抽取/AI 摘要/nano-banana 出图/语音转写）

**不触发：** 纯 SQL CRUD、systemd/nginx 运维、纯前端样式、无 AI 的 Excel 清洗、git 操作

---

## 防幻觉机制

三色来源标注贯穿全文：【已公开来源】/【思想转述】/【行业共识/补充】；不出现带引号的直接引语；估算必标"未验证"。

---

## 关键口径

- eval 样本量：至少 20 条，10 条算探索性
- 九估算模板：当前 ~[X] / 目标 ~[Y]（两个数，不是一个）
- 误触发时有退出协议，不强行套用

---

## 验证方式

`ls ~/.claude/skills/karpathy-mindset/` 和 `ls ~/.codex/skills/karpathy-mindset/` 确认目录存在；`shasum -a 256` 确认 Claude Code 与 Codex 两份 `SKILL.md` 完全一致：`ead25698e8475d9186286e0872bfeece37ebf999408e3b36f0b54654adeb89fb`。

## 后续复用

- 鲸锐日报有 AI 功能落地（AI 摘要、风险检测）时，把真实 prompt/eval 文件路径回填到 skill 示例区
- skill 用过几次后，按真实场景调整触发粒度

---

*接入索引：[[AI协作/工作日志与提示词/AI协作索引]]*

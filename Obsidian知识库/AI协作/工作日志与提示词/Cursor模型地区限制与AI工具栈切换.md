---
title: Cursor模型地区限制与AI工具栈切换
date: 2026-06-06
type: note
tags:
  - AI协作
  - Cursor
  - 工具栈
---

# Cursor模型地区限制与AI工具栈切换

## 一句话结论

2026-06-06，Cursor Pro 在中国区账号/网络环境下只剩 Composer、Grok、Kimi 等少量模型，Cursor 支持回复确认“模型当前在该地区不可用”；后续主工作流从 Cursor 转为 **VS Code + Codex**。

## 事件摘要

- 用户为 Cursor Pro 月付订阅，账单页显示当前计划为 Pro，续费日为 2026-07-02。
- Cursor 更新后，`Settings > Models` 只显示：
  - Composer 2.5
  - Grok Build 0.1
  - Grok 4.3
  - Kimi K2.5
- GPT、Claude、Gemini 等常用 premium models 消失。
- Cursor 同时反复提示 `taking longer than expected` / `reconnecting`。
- 已尝试重新登录、网络诊断、HTTP/1.1 compatibility mode、代理/TUN、关闭第三方插件/配置、清缓存、降级到 Cursor 3.6 ARM64，问题仍存在。

## 官方反馈

Cursor 支持工单号：`T-D39681`。

Cursor AI Support Assistant 回复确认：

- 缺失模型“currently unavailable in your region”。
- 建议使用 Auto 或当前模型选择器里可见模型。
- 初次拒绝退款，理由为不符合退款资格。
- 用户追问后，支持方表示已转给 teammate 进一步 review。

## 当前处理状态

- 已取消续费或进入取消流程：取消后当前周期仍可用到 2026-07-02。
- 已向 Cursor 提交退款申请，理由为订阅期内核心 premium models 突然不可用，服务内容发生实质变化。
- 等待 Cursor 人工复核退款。

## 后续 AI 工具栈

### 主工作流

- **VS Code**：作为本地编辑器、预览器和项目文件入口。
- **Codex Desktop / Codex CLI**：作为主要 AI 编程与文件操作 agent，负责读项目、改代码、跑测试、生成交付物、同步 Obsidian 和 work_log。
- **Lexar2T AI 工作台规约**：继续以 `~/Desktop/AI工作台/AGENTS.md` 为真源；本机工作区 `/Users/sardguo/Desktop/AI工作台` 作为日常入口。

### 备用工具建议

- **Claude Code**：适合长上下文代码排查、方案讨论、复杂文档理解；需要保持项目 memory 和 AGENTS 入口可读。
- **ChatGPT / Codex 网页或桌面端**：适合跨资料推理、生成方案、写作和调试说明。
- **OpenAI API / Agents SDK**：如果后续要做稳定自动化，可用自己的 API Key 建内部小工具，避免被单一 IDE 订阅绑住。
- **Cline / Roo Code + 自有模型 API**：可作为 VS Code 内的备选 agent，但要谨慎处理 API Key 和成本。
- **Kimi / 通义 / DeepSeek 等国内可用模型**：适合中文资料整理、营销文案、表格总结；代码和生产改动仍建议由 Codex/Claude Code 做最终验证。

## 使用原则

- 不再把 Cursor 作为核心生产工具；可保留到订阅周期结束，用可见模型做轻量尝试。
- 关键业务文件、记忆、规约和交付物继续落在 Lexar2T 统一目录，不依赖某个 IDE 的私有记忆。
- 涉及生产服务器、凭证、付费订阅、删除/回滚等高风险动作仍按 AGENTS.md 规则先确认。

## 验证方式

- Cursor 界面截图确认模型列表只剩 4 个。
- Cursor Billing 页面确认 Pro 订阅仍有效。
- Cursor 支持邮件确认地区不可用并转人工复核。
- 本 OB 笔记已接入 `AI协作索引.md`。

## 后续可复用方式

以后遇到类似“AI 工具突然模型缺失/订阅能力缩水”的情况，优先按以下顺序排查：

1. 确认订阅状态和模型列表截图。
2. 尝试重新登录、网络诊断、系统级代理/TUN、清缓存、降级。
3. 如果跨版本仍缺失，判断为账号/地区/后端 feature flag 问题。
4. 保留截图和工单，申请人工复核或退款。
5. 把主工作流迁回开放工具栈，避免依赖单一 IDE。

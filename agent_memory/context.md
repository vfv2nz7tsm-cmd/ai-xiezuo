# 项目上下文 · Cursor 唯一 Agent

更新时间：2026-06-02

## 角色

郭仲奇指定 **Cursor 为 Lexar2T AI 协作唯一 Agent**。规约单一真源：`/Volumes/Lexar2T/AI协作/AGENTS.md`。

## 目录地图

| 路径 | 用途 |
|------|------|
| `/Volumes/Lexar2T/鲸锐体育/` | 业务定稿（数据/营销/文档/学习资料/技术系统） |
| `/Volumes/Lexar2T/AI协作/暂存/` | 草稿、设计对接、生产 HTML 拉取副本 |
| `/Volumes/Lexar2T/AI协作/脚本/` | 一次性工具 |
| `/Volumes/Lexar2T/AI协作/Obsidian知识库/` | 长期记忆索引（摘要+路径，非原件保险柜） |
| `/Volumes/Lexar2T/AI协作/记忆备份/*-memory-2026-05-23/` | 跨工具 work_log 与 memory 备份 |
| `agent_memory/{context,progress,bugs}.md` | 当前会话/任务状态（本仓库内） |

禁止：Lexar2T 根散落、`workbuddy/`、`vs code/` 重建、生产源码长期放本地。

## 生产系统 · 鲸锐日报 V2

- `81.70.174.77:/opt/jingrui-daily-v2`，`:8898`，`daily-report.service`
- 新 API → `routes/` + `route_table.py`，尽量不动 `app.py`
- 写生产：用户显式批准 → 备份 → 部署 → `tools/smoke_test.sh` → 浏览器实测
- 关键页：entry / 三类提报 / summary / export / 物资 inventory / 角色权限·审批·审计（2026-06-02 新增 tab）

## 小麦 API

- 只读同步 SQLite；课耗日期≠日级课消真值；库存课时=估算口径
- 凭证仅在服务器 `secure/`，零文件化

## 知识库读序（处理业务任务前）

1. `Obsidian知识库/首页.md` → `鲸锐体育/业务记忆总索引.md`
2. 高频问答 → `鲸锐体育/鲸锐体育常用问答入口.md`
3. 日报问题 → `鲸锐体育/日报系统/日报系统索引.md`
4. 协作规则 → `AI协作/工作日志与提示词/个人使用画像-郭仲奇-跨AI协作版.md`

## 活跃风险（见 bugs.md）

- Stitch / OpenDesign 静态稿不可原样替换生产提报（无真实 `/api/submit`）
- 新 payload 字段需观察填报质量再进聚合统计
- Obsidian 不写敏感明细

## Obsidian 同步纪律（用户要求 2026-06-02）

- 每次实质工作结束：**主动**写 OB 摘要（结论、成品路径、口径、验证、回滚），接入 `日报系统索引` / `业务记忆总索引` / `AI协作索引`；不等用户提醒。
- 完整 HTML/大文件只记路径，正文放 `鲸锐体育/` 或 `AI协作/暂存/`。

## 近期生产状态（2026-06-02）

- 已上线：配置中心个人目标修复、汇总校区目标列、驾驶舱月初默认日期、总控台 Logo、`principal` revGoal
- OB 摘要：[[鲸锐体育/日报系统/日报系统维护记录-20260602]]
- Stitch 提报换皮草稿在 `暂存/stitch提报页迁移_20260602/`，**未**上生产

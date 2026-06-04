---
name: business-systems
description: 鲸锐体育生产系统拓扑——日报系统在 81.70.174.77 云端、Xiaomai API 只读集成、密钥处理边界
metadata: 
  node_type: memory
  type: project
  originSessionId: 3a4020f0-39d6-4896-8439-1d5e4f36a773
---

**鲸锐日报系统（生产）：**
- 云服务器：`81.70.174.77`
- 主端口：`8898`
- V2 源码：`/opt/jingrui-daily-v2`（SQLite 后端的 `app.py`）
- 关键页面：`summary.html`（实时台）、`export.html`（手动查询/导出）、`principal_feishu.html`、`coach_feishu.html`、`consult_feishu.html`
- 服务/定时器：`daily-report.service`、`jingrui-daily-report.timer`、`jingrui-daily-report-catchup.timer`

**架构与扩展（2026-05-22 后）：**
- `app.py` 仍是单入口启动文件，但加了路由扩展点
- `route_table.py` — 共享 EXTRA_ROUTES 字典 + `@register_route` 装饰器
- `routes/` 包 — 新增功能在这里写独立模块，自动注册，**完全不用动 app.py**
- 加新接口流程：写 `routes/<feature>.py` → 在 `routes/__init__.py` 加 import → 重启服务
- `tools/smoke_test.sh` — 17 个 GET 接口快照比对脚本，大改 app.py 后必跑
- `html/footer.js` — 共用页脚，ICP 备案号占位变量在文件顶部
- 详细见 [[work-log]]

**Why:** 这套系统是用户的真实生产业务，云端是唯一权威源，用户明确说过"日报系统部署在云端服务器，这事不要让我再跟你强调"。V1 老系统已退役，老笔记里的 Python HTTPServer 写法属于历史。

**How to apply:**
- 涉及日报/经营报表的任务：默认假设云端是 source of truth，不要先在本地翻找
- 改 UI/字段语义时，所有相关角色页 + summary/export 都要顺手核一遍，别只查改过的那一个
- 生产改动：先本地/暂存验证 → 时间戳备份 → 小范围部署 → 验证 `/health/deep` 和真实页面
- 重大字段语义变化时（如 `consume_amt`、`new_amt`、`renew_amt`），下游计算/展示要 grep 一遍

**Xiaomai API（小麦）集成边界：**
- 验证过的可用调用形态：`requests.post(..., json=params)`、RSA2 签名（排除 sign 字段、排序后签）、分页用 `current/size`（不是 `pageNo/pageSize`）
- 订单按 `createStart/createEnd`（毫秒）筛、课耗按 `checkedDateStart/checkedDateEnd` 筛
- 课耗 `checkedDate` ≠ 真实上课日期，所以日级课消别拿 Xiaomai 当真，留给日报系统
- 库存课时只能给"估算口径"，不能当官方余额（早期没记 168元8节引流课包和大量赠课）
- **保持只读**：`xiaomai_sync.py` 只往本地 SQLite 同步，写方法被 `WRITE_METHODS` denylist 禁掉
- 凭证存 `/opt/jingrui-daily-v2/secure/xiaomaiapi_config.json`（600 权限），不能进 HTML 或前端 JS

**密钥处理：**
- 老的 WorkBuddy/OpenClaw/Hermes 记忆文件里有真实 API key、网关 token——记得"它们存在哪里"，但**绝不**把字面值复制到任何摘要、报告、记忆、终端输出、交付物里
- 校验密钥用"存在/长度/下游成功"判断，不要回显
- 新增 token（如 `KINGSOFT_DOCS_TOKEN`）优先用 keychain 持久化

参见 [[user-identity]] [[external-paths]]

# Claude Code 项目记忆 · AI工作台

更新时间：2026-07-07

## 先说结论

桌面 AI 工作台是 Cursor / Claude / Codex 的**唯一 AI 真源**；业务定稿在 `~/Desktop/鲸锐工作台/`。**开任务先读** `agent_memory/SYNC.md`；生产审计链 `agent_memory/production_deployments.md`。项目记忆桶：`~/.claude/projects/-Users-sardguo-Desktop-AI---/memory/MEMORY.md`

## 用户与业务

- 用户：郭仲奇 / `sardguo`
- 公司：宁夏光耀集团·鲸锐体育运动有限公司
- **10 个校区**（银川 8 + 吴忠 2；详见 `cursor-business-context.md`）
- 默认中文

## 工作区边界

- 本机工作台：`/Users/sardguo/Desktop/AI工作台/`
  - 当前唯一指定 AI 工作目录；根目录 `AGENTS.md` 是跨工具规约真源。
- Lexar2T：`/Volumes/Lexar2T/`
  - 历史来源或可选备份；除用户明确要求，不再作为规则真源。
- 日报生产服务器：
  - 生产唯一源：`81.70.174.77:/opt/jingrui-daily-v2`
  - 本地任何 `app.py`、`html/` 都不是生产权威。

## 必读文件

在桌面工作台开新 Claude Code 对话时，先读：

1. `/Users/sardguo/Desktop/AI工作台/CLAUDE.md`
2. `/Users/sardguo/Desktop/AI工作台/AGENTS.md`
3. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/cursor-business-context.md`
4. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_context.md`
5. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_progress.md`
6. `/Users/sardguo/Desktop/AI工作台/02-AI上下文包/agent_memory_bugs.md`

不要再读取 `02-AI上下文包/AGENTS.md` 旧快照；该文件已移除，避免和根目录真源冲突。

## 鲸锐日报系统核心记忆

### 生产拓扑

| 项 | 值 |
|---|---|
| 服务器 | `81.70.174.77` |
| 端口 | `8898` |
| 域名 | `https://jrsport.cn` |
| 源码 | `/opt/jingrui-daily-v2/` |
| **现役 Web** | **`daily-report-container.service`**（Podman `jingrui-daily-prod`） |
| 重启 | `systemctl restart daily-report-container`（勿 `restart daily-report`） |
| 数据库 | `jingrui.db` 配置/目标/考勤；`data/reports.sqlite3` 或 `data/reports.db` 日报数据 |
| 鉴权 | **`jr_session` Cookie** + 企微 session；URL `?token=` 已拒（2026-06-23） |

### 关键页面

- `/entry.html`：员工入口
- `/coach_feishu.html`：教练提报
- `/consult_feishu.html`：顾问提报
- `/principal_feishu.html`：校长提报
- `/summary.html`：总控台
- `/summary_report.html`：日报汇总
- `/ops_dashboard_content.html`：运营驾驶舱
- `/xiaomai_dashboard_content.html`：小麦经营中台
- `/admin_config_content.html`：配置中心
- `/inventory_stock.html`：物资管理
- `/attendance.html`：考勤

### 路由扩展规则

新增 API 不直接改 `app.py`：

1. 写 `routes/<feature>.py`
2. 用 `@register_route("GET", "/api/x")` 或对应方法装饰
3. 在 `routes/__init__.py` 加 `from . import <feature>`
4. 重启 `daily-report-container`

历史坑：`register_route` 必须来自独立 `route_table.py`，不要让 `__main__` 和 `app` 两套路由表分裂。

### 生产操作纪律

- 只读检查可直接做：
  - `systemctl status daily-report-container --no-pager -l`
  - `curl -sS http://127.0.0.1:8898/health`
  - `find /opt/jingrui-daily-v2 -maxdepth 2 -type f | sort`
- 写生产、重启服务、部署、回滚必须先得到用户明确批准。
- 改 `app.py` 前必须备份：`cp app.py app.py.bak.<reason>_$(date +%Y%m%d_%H%M%S)`
- 部署后必须跑：`tools/smoke_test.sh`
- 大改后让用户浏览器实测主路径，不只看 HTTP 200。
- 凭证、密钥、token、webhook 不进输出、不进日志、不进 Obsidian。

## 日报数据口径

- 消课字段：API 用 `consume`，目标单位万元，实际单位元，达成率用目标 × 10000 对比。
- 营收字段：校长日报 `revenue`，目标单位万元。
- 新签：
  - 顾问：`new_num`、`new_amt`
  - 教练：`new_cards`、`new_sign`
  - 系统已取消“新签人数目标”，只保留营收和消课两个目标维度。
- 续费：
  - 教练：`renew_revenue`
  - 顾问：`renew_amt`

## 提报页校验规则

截至 2026-06-05：

- `validate()` 硬拦截只拦校区和姓名为空。
- `data-required="true"` 才算必填。
- 教练必填：`trainingQuality`、`tomorrowAction1/2/3`
- 顾问必填：`tomorrowAction1/2/3`
- 校长必填：`present`、`tomorrowAction` 标题行
- `remark`、`leave`、`absent` 永远不要设为 required。
- `validateField()` 用 `el.dataset.required === 'true'`，不要用 `textContent.includes('*')` 判断。

## 教练课时费与职级单价（2026-06-11）

- **职级单价 D（全区统一）**：初 70 / 中 80 / 高 90；实习 35。吴忠不再单独 50/60/70。
- **6 月起课时费（口径甲）**：`(全价节×D + 半价节×D×50%) × (50% + 50%×消课率系数)`；无消课目标系数 1.0。
- **提佣**：全区同一 `commission_rules` 跳档。
- **教学主管**：2026-06 起不计教练课时费。
- **生产代码**：`tools/lesson_sessions.py`、`routes/salary.py`；备份 `*.bak.unified_level_rates_*`。
- **OB**：`/Users/sardguo/Desktop/AI工作台/Obsidian知识库/鲸锐体育/薪酬绩效/教练职级单价全区统一.md`

## 小麦 API 记忆

- Xiaomai 只读同步，不写小麦。
- 调用用 RSA2 签名，分页 `current/size`，不是 `pageNo/pageSize`。
- 订单按 `createStart/createEnd` 筛；课耗按 `checkedDateStart/checkedDateEnd` 筛。
- 小麦课耗日期不等于日报系统日级课消真值。
- 库存课时只能作为估算口径，不能当官方余额。
- 凭证只在生产服务器 secure 配置中，不能写入本地文件或回复。

## 近期状态与风险

- 物资 RBAC 已上线：物资入口仅校长；校长入库/出库申请；HR 石曼审批出库。
- 企微登录已接入；`/api/me` 返回用户信息和小麦权限。
- 服务端企微自动推送曾上线：`/api/submit` 后写 `wecom_pushed`。
- Stitch / OpenDesign 静态稿不能原样替换生产提报页，因为可能没有真实 `/api/submit` 或缺少字段。
- 新设计稿的过程字段进入聚合统计前，需要先确认后端 payload 和汇总页消费逻辑。

## Lexar2T 未挂载时

不能假装写入外置硬盘。先写本机离线队列：

`/Users/sardguo/Desktop/AI工作台/agent_memory/lexar_offline_queue/`

- `work_logs/`：离线 work_log
- `obsidian_notes/`：脱敏 Obsidian 摘要
- `deliverables/`：待归位交付物
- `manifests/`：同步记录

挂盘后运行（Lexar 与桌面 `agent_memory` 三件套保持字节级一致）：

`/Users/sardguo/Desktop/AI工作台/脚本/sync_ai_memory_mirror.sh`

## 工作日志

每次完成实质工作都要写 work_log。Lexar2T 挂载时写：

`/Users/sardguo/Desktop/AI工作台/记忆备份/codex-memory-2026-05-23/work_log.md`

或 Claude 对应：

`/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`

Lexar2T 未挂载时，先写入离线队列 `work_logs/`。

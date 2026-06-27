# 鲸锐体育日报系统 · Cursor 业务速查

> 每次开新 Cursor 对话时，把这份文件拖进上下文。不需要全读，遇到相关模块时查对应章节。

---

## 0. 基本信息

- **公司**：宁夏光耀集团·鲸锐体育运动有限公司
- **业务**：青少年体育培训（小篮球为主），8个校区
- **校区名称**（系统内用全称）：一中校区、二中校区、阅海校区、湖畔校区、十二小校区、实验二小校区、吴忠校区、中海环宇校区
- **用户**：郭仲奇（老板，sardguo），沟通全程中文

---

## 1. 系统架构

| 项 | 值 |
|---|---|
| 服务器 | `81.70.174.77` |
| 端口 | `8898` |
| 源码 | `/opt/jingrui-daily-v2/` |
| 数据库 | `jingrui.db`（配置/目标/考勤）、`data/reports.db` 或 `data/reports.sqlite3`（日报数据）|
| service | `daily-report.service` |
| 域名 | `https://jrsport.cn` |
| token | 走 query param `?token=jingrui2026@report`，不走 Header |

**路由扩展规则（重要，绝不动 app.py）：**
- 新接口写 `routes/<feature>.py`，用 `@register_route("GET", "/api/x")` 装饰
- 在 `routes/__init__.py` 加 `from . import <feature>`
- 重启 service：`systemctl restart daily-report`

---

## 2. 页面清单

| 页面 | 路径 | 用途 |
|---|---|---|
| 员工提报入口 | `/entry.html` | 员工选身份后进各角色提报页 |
| 教练提报 | `/coach_feishu.html` | 教练日报填写 |
| 顾问提报 | `/consult_feishu.html` | 顾问招生日报填写 |
| 校长提报 | `/principal_feishu.html` | 校长经营日报填写 |
| 总控台 | `/summary.html?token=jingrui2026@report` | 老板/管理用，侧栏导航 |
| 日报汇总 | `/summary_report.html` | 总控台 iframe 子页 |
| 运营驾驶舱 | `/ops_dashboard_content.html` | 趋势/漏斗/达成率 |
| 小麦经营中台 | `/xiaomai_dashboard_content.html` | 白名单五人可见 |
| 配置中心 | `/admin_config_content.html` | 校区/人员/目标配置 |
| 物资管理 | `/inventory_stock.html` | 进销存 |
| 考勤 | `/attendance.html` | 请假/出勤 |
| 明日动作 | `/tomorrow_actions_content.html` | 明日三件事汇总 |

---

## 3. 已有 API（重要，不要重复造）

```
GET  /api/targets?month=2026-06               校区月度目标
POST /api/targets                             保存校区目标（consume 字段存消课，非 renewal）
GET  /api/targets/achievement?month=2026-06   目标+实际+达成率
GET  /api/personal_targets?month=&campus=&name=  个人目标
POST /api/personal_targets                    保存个人目标
GET  /api/personal_targets/list?month=        管理员用列表
GET  /api/me                                  当前登录用户信息（企微session）
GET  /api/wecom/session                       企微登录状态
GET  /api/wecom/login-url                     获取企微授权跳转链接
GET  /api/wecom/callback                      企微 OAuth 回调
POST /api/wecom/logout                        退出登录
GET  /api/config                              系统配置（校区/人员/目标）
POST /api/submit                              提交日报
```

---

## 4. 数据口径（踩过坑，必看）

**消课字段**：
- 后端 API 用 `consume`，不是 `renewal`（renewal 是数据库列名，API 层已映射）
- 消课目标单位：**万元**；实际值单位：**元**；达成率计算时目标×10000再比

**营收字段**：
- 校长日报字段：`revenue`
- 营收目标单位：**万元**

**新签**：
- 顾问：`new_num`（人数）、`new_amt`（金额）
- 教练：`new_cards`、`new_sign`
- **系统内已取消「新签人数目标」，只保留营收和消课两个目标维度**

**续费**：
- 教练：`renew_revenue`
- 顾问：`renew_amt`

**小麦API**：分页用 `current/size`，不是 `pageNo/pageSize`；只读，写方法被 denylist 禁

---

## 5. 校验逻辑（2026-06-05 修复后的正确规则）

三端提报页统一规则：
- **硬拦截**（`validate()`）：只拦校区和姓名为空
- **必填字段**（`data-required="true"`）：
  - 教练：`trainingQuality`、`tomorrowAction1/2/3`
  - 顾问：`tomorrowAction1/2/3`
  - 校长：`present`（在岗人数，填0可过）、`tomorrowAction` 标题行
- **软提醒**（`softCheck` + `warnModal`）：数据异常提醒，用户可强制提交
- **绝对不加**：`remark`、`leave`、`absent` 永远不加 `data-required`
- `validateField()` 用 `el.dataset.required === 'true'` 判断，禁止用 `textContent.includes('*')`

---

## 6. 企微登录

- 配置在 `/opt/jingrui-daily-v2/secure/wecom.json`（600权限，勿提交git）
- `corp_id`：`ww883cbc558c248180`，`agent_id`：`1000005`
- 回调地址：`https://jrsport.cn/api/wecom/callback`
- Session 存 cookie `jingrui_session`，7天有效
- `/api/me` 返回 `xiaomai_allowed`，小麦白名单判断用这个，不用 `?viewer=` 参数

**小麦白名单五人**：郭仲奇、黄泳翔、管恩惠、石曼、陈婷

---

## 7. 操作纪律

- **改文件前备份**：`cp app.py app.py.bak.<reason>_$(date +%Y%m%d_%H%M%S)`
- **部署后跑smoke**：`tools/smoke_test.sh`（17个接口）
- **绝不直接改 app.py** 加新路由，走 routes/ 扩展点
- **凭证零出现**：密钥/token/webhook 不进任何输出、注释、git
- **数据库路径**：`jingrui.db` 在根目录，`reports.sqlite3` 在 `data/` 下，别搞混
- 同一报错两次失败必须换思路

---

## 8. 目录约定

```
业务交付物    → /Volumes/Lexar2T/鲸锐体育/<对应桶>/
AI草稿/暂存   → /Volumes/Lexar2T/AI协作/暂存/
脚本          → /Volumes/Lexar2T/AI协作/脚本/
能力建设      → /Volumes/Lexar2T/AI协作/Codex能力建设/
```

---

## 9. 待做事项（截至 2026-06-05）

- [ ] 薪资模块（等HR整理表格，结构：底薪+课时费+绩效）
- [ ] 企微推送（每日汇总定时发给老板）
- [ ] 考勤→薪资打通
- [ ] 续费预警（顾问日报续费池快到期提醒）

---

*本文档由 Claude 整理，与 AGENTS.md 同源，Cursor 专用精简版。有改动直接告知 Claude 更新。*

---
title: Token安全改造与花名册鉴权
date: 2026-06-19
type: changelog
tags:
  - 日报系统
  - 技术系统
  - 安全
---

# Token安全改造与花名册鉴权

## 一句话结论

2026-06-17～19 完成日报前端 Token/Cookie/Redis/HTTPS 改造；06-19 修复提报 401 与教练页 `__jrReady` 故障；**P0 修复**免鉴权 `/api/roster` 曾泄露薪酬字段，已改为白名单过滤。

## 生产变更摘要

| 项 | 内容 |
|----|------|
| 正式入口 | `https://jrsport.cn`（Nginx 443 → 8898） |
| Session | `jr_session` httpOnly + Secure Cookie；Redis db1 持久化 |
| 兼容期鉴权 | Cookie / 企微 Session / URL `?token=` / `localStorage jr_compat_token` 四级兜底 |
| 花名册 GET | 未鉴权：仅 `name/position/role/need_report/status/supervisor`；已鉴权：完整字段 |
| 后端 | `routes/legacy_session.py`、`utils/redis_client.py`、`app.py` `filter_roster_public()` |

## 故障与热修复（06-19）

1. **教练页 Can't find variable `__jrReady`**：`coach.html` 漏声明，已补。
2. **加载花名册 401**：企微 webview 存不住 Cookie；compat token 从 sessionStorage 改 **localStorage**；fetch 带 token 回退。
3. **薪酬泄露 P0**：为修 401 放开 GET `/api/roster` 时返回了 `base_salary` 等；已白名单过滤，管理页带鉴权仍拿全量。

## 成品与脚本（桌面工作台）

| 类型 | 路径 |
|------|------|
| HTML 归档 | `/Users/sardguo/Desktop/AI工作台/暂存/日报系统Token安全与花名册鉴权_20260619.html` |
| 部署脚本 | `脚本/jingrui_token_security_deploy.py`、`jingrui_auth_hotfix.py`、`jingrui_fix_401_submitdata.py`、`jingrui_roster_leak_fix.py` |
| work_log | `记忆备份/claude-memory-2026-05-23/work_log.md` |

## 验证方式

```bash
# 裸开花名册无薪酬
curl -s https://jrsport.cn/api/roster | grep base_salary   # 应无输出

# 带鉴权有薪酬（管理用途）
curl -s "https://jrsport.cn/api/roster?token=<填报token>" | grep base_salary

# 服务
systemctl is-active daily-report
bash /opt/jingrui-daily-v2/tools/smoke_test.sh
```

## 填报入口（兼容期）

- 推荐：`https://jrsport.cn/entry.html`（首次建议仍用带 token 的二维码链接，写入 localStorage 兜底）
- 总控台：`https://jrsport.cn/summary.html`（企微扫码）

勿在 OB 正文写明文 token；配置在服务器 `config.json` `access_token`。

## 回滚锚点

- `app.py.bak.roster_leak_*` / `*.bak.fix401_*` / `*.bak.token_sec_*`
- `html/*.bak.hotfix_*`、`routes/legacy_session.py.bak.*`
- 回滚后 `systemctl restart daily-report`

## 后续（Part D，约 7 月初）

- 子页 iframe（`_content.html`）全面去硬编码 token
- 后端删除 URL token 兼容分支
- 评估是否收回 roster 免鉴权（依赖 localStorage + 企微）

## 来源

- 执行方案：`jingrui_cursor_plan.md`、`jingrui_token_security_plan.md`、`jingrui_fix_plan_401_submitdata.md`、`jingrui_urgent_roster_leak_fix.md`
- 生产路径：`/opt/jingrui-daily-v2/`

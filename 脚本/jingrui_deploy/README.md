# jingrui_deploy · 日报生产部署

**均在生产机** `81.70.174.77:/opt/jingrui-daily-v2` **上执行**（或 scp 后 ssh 执行），除非注明本地预览。

**纪律：** 改前 `cp` 备份 → 部署 → `bash tools/smoke_test.sh` → 浏览器实测。无明确批准不做破坏性操作。

---

## 鉴权 / Token / Session

### jingrui_token_phase1_deploy.py

| 项 | 说明 |
|----|------|
| 用途 | Token 阶段一：移除 URL `?token=` 兼容，保留 exchange → `jr_session` |
| 输入 | 生产 `html/common.js` 等 |
| 输出 | 就地修改 + `.bak.*` 备份 |
| 运行 | 生产：`python3 jingrui_token_phase1_deploy.py` |
| 风险 | **写生产 HTML/JS**；需 smoke + 全站登录回归 |

### jingrui_token_phase1_cleanup.py

| 项 | 说明 |
|----|------|
| 用途 | 阶段一收尾：清理残留 token 相关代码行 |
| 风险 | **写生产** |

### jingrui_token_security_deploy.py

| 项 | 说明 |
|----|------|
| 用途 | Token 安全改造批量部署（2026-06-08 批次） |
| 风险 | **写生产**；历史包，新改优先走 routes |

### jingrui_redis_session_deploy.py

| 项 | 说明 |
|----|------|
| 用途 | Session 迁 Redis + 相关配置 |
| 风险 | **写生产**；涉及 `daily-report` 重启 |

### jingrui_https_cookie_secure.py

| 项 | 说明 |
|----|------|
| 用途 | `jr_session` Cookie 加 Secure；检查 certbot |
| 风险 | **写生产** |

### jingrui_auth_hotfix.py

| 项 | 说明 |
|----|------|
| 用途 | 教练页 `__jrReady` + Cookie/token 回退热修 |
| 风险 | **写生产** |

### check_auth_exchange_usage.sh

| 项 | 说明 |
|----|------|
| 用途 | 监控 `/api/auth/exchange` 调用量（评估是否下线 exchange） |
| 输入 | 可选天数，默认 7 |
| 输出 | 终端统计 |
| 运行 | 生产：`bash tools/check_auth_exchange_usage.sh 7` |
| 风险 | **只读** nginx/日志 |

### smoke_test_bearer.sh

| 项 | 说明 |
|----|------|
| 用途 | Bearer/session 相关 smoke 补充 |
| 风险 | 可能写 `data_quality_issues`；日常用 `smoke_readonly.sh` |

---

## 功能热修复

### jingrui_fix_401_submitdata.py

| 项 | 说明 |
|----|------|
| 用途 | localStorage 兼容 + 公开 roster GET + submitData 事件化 |
| 风险 | **写生产** |

### jingrui_roster_leak_fix.py

| 项 | 说明 |
|----|------|
| 用途 | P0：`/api/roster` 白名单过滤薪酬字段 |
| 风险 | **写生产 routes** |

### jingrui_validate_scroll_toast.py

| 项 | 说明 |
|----|------|
| 用途 | 填报校验失败时 scroll + toast UX |
| 风险 | **写生产 HTML** |

### jingrui_cursor_plan_deploy.py

| 项 | 说明 |
|----|------|
| 用途 | Cursor 执行方案批量落生产（历史大包） |
| 风险 | **写生产多文件**；用前核对是否仍需要 |

---

## 回滚通用

```bash
cp /opt/jingrui-daily-v2/html/xxx.bak.YYYYMMDD_HHMMSS /opt/jingrui-daily-v2/html/xxx
systemctl restart daily-report   # 仅当改了 Python 路由时
bash /opt/jingrui-daily-v2/tools/smoke_test.sh
```

本地镜像副本：`00-每日入口/鲸锐体育资料库/技术系统/01_日报系统/patches/`

# work_log 待同步 Lexar2T

## 2026-06-06｜修复日报提交 400 与校长企微双推

- 日期：2026-06-06
- 做了什么：修复教练/教务 POST `/api/submit` 因内容校验过严返回 400（iOS Safari 显示 Load failed），以及校长页服务端+前端重复推送企微两条消息的问题。
- 改了哪些文件 / 路径：
  - `/opt/jingrui-daily-v2/html/principal_feishu.html`：`submitBtn` handler 读取 `result.wecom_pushed`，服务端已推则跳过前端 `sendWecom`
  - `/opt/jingrui-daily-v2/tools/report_content_validate.py`：教练仅要求明日动作 ≥1 条，不再强制训练复盘/3 条/字数；教务取消强制校验
  - 备份：`principal_feishu.html.bak.double_wecom_20260606_090151`、`report_content_validate.py.bak.soft_validate_20260606_090151`
- 验证方式：`systemctl is-active daily-report` → active；`curl http://127.0.0.1:8898/health` → healthy；`tools/smoke_test.sh` 全通过；服务端单元测试：教练填「无」+1 条动作通过、0 条动作仍拦截、教务填「无」通过。
- 可回滚锚点：恢复上述 `.bak.*` 文件后 `systemctl restart daily-report`。

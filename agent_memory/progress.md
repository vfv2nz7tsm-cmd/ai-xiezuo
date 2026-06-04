# 当前任务进度

## 任务描述

鲸锐日报 **V3 一体化**：备案等待期在 `暂存/jingrui-v3-bundle_20260602/` 并行开发；管局通过后一次上线。

## 成功标准

- 发布包齐全：routes + html + nginx + DEPLOY.md
- 上线窗口：备份 → 部署 → smoke → 浏览器实测
- 老板批准后才写生产

## 当前状态（2026-06-02）

- [x] 生产改动纪律：只读可自查，写入需批准
- [x] 拉取生产 summary.html / entry.html 基线
- [x] `routes/attendance.py` + `routes/wecom_auth.py`
- [x] `attendance.html` + `common.js`
- [x] summary 物资/考勤 Tab；entry 更多功能
- [x] nginx 草稿、DEPLOY.md、进度 HTML
- [x] 企微 corp_id 已收；Secret 已重置（新串待部署时写入 secure/wecom.json，勿进聊天）
- [ ] 企微网页授权等 jrsport.cn（企微不接受 IP）
- [ ] 企微权限：改用 snsapi_base + 花名册 userid 对照，不依赖敏感信息开关
- [ ] 备案通过 → 统一部署（含 HTTPS + 企微回调）

## 发布包路径

`/Volumes/Lexar2T/AI协作/暂存/jingrui-v3-bundle_20260602/`

## 阻塞

- 管局备案、企微凭证、上线批准

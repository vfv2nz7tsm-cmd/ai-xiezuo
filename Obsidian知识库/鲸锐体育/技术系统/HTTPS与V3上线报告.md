---
title: HTTPS 与 V3 上线报告
date: 2026-06-04
type: changelog
tags:
  - 技术系统
---

# HTTPS 与 V3 上线报告

## 一句话

「干吧」已执行：证书、V3、企微配置、smoke 均 OK；**外网 HTTPS 已通**（443 放行后复测）；正式入口 **https://jrsport.cn**。

## 成品

`~/Desktop/鲸锐工作台/技术系统/HTTPS与V3上线报告_20260604.html`

## 入口

| 用途 | URL |
|---|---|
| 正式入口 | https://jrsport.cn |
| HTTP | 自动 301 跳转 HTTPS |
| 备用直连 | http://81.70.174.77:8898 |
| 考勤页 | http://jrsport.cn/attendance.html |

## 验证

- smoke_test.sh 通过
- 回滚：app.py.bak.https_v3_* · /root/backup_pre_https_v3_*.tgz

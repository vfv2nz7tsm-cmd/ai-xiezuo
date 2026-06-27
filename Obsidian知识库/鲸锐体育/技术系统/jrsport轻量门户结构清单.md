---
title: jrsport.cn 轻量门户结构清单
date: 2026-06-04
type: changelog
tags:
  - 技术系统
---

# jrsport.cn 轻量门户结构清单

## 一句话结论

根域名现等同日报 `entry`，非空白；轻量 v1 建议 **方案 A**：`/` 新门户、`/entry.html` 不变，复用 V3 设计令牌 + `footer.js`。

## 成品

`~/Desktop/鲸锐工作台/文档/jrsport轻量门户结构清单_20260604.html`

## Skills 分工

| Skill | 阶段 |
|-------|------|
| workbuddy-marketing-skills | 结构与文案口径 |
| brainstorming | 拍板后再实现 |
| guizang-ppt-skill | 二期视觉可选 |
| playwright | 上线验收 |

## v1 范围

- 页眉 Logo、Hero、员工日报主 CTA、8 校区标签、弱家长联系区、ICP 页脚
- 不做：报名、小麦、企微登录、CMS、校区详情页

## 验收

`/` 有品牌首屏；CTA → entry；smoke 无回归。

## 下一步

用户说「干吧」→ 起草 `index.html` 并改生产根路径映射。

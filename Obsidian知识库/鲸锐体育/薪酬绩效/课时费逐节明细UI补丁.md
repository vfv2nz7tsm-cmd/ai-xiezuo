---
title: 课时费逐节明细UI补丁
date: 2026-07-01
type: guide
tags:
  - 薪酬绩效
  - 日报系统
  - 课时费
---

# 课时费逐节明细 UI 补丁

**一句话结论：** 薪酬页「课时费→明细」弹层的本地 UI 补丁提案（未部署生产），突出职级单价 D、消课系数 E、全价/半价节、&lt;8 人半价提示、缺 `lesson_sessions` 按 0 计风险。

## 来源

- [[鲸锐体育/薪酬绩效/教练职级单价全区统一|教练职级单价全区统一]]
- [[鲸锐体育/日报系统/课时费制度对齐与缺报治理方案|课时费制度对齐 R 批次]]
- 开放待办：`salary_content.html` 课时费明细展示

## 成品路径（本地补丁包）

```
~/Desktop/AI工作台/暂存/salary_lesson_detail_ui_patch_20260701/
├── DESIGN.md
├── salary_lesson_detail_mock.html
└── patch_notes.md
```

## 关键口径

- 单节：结算人数 ≥8 全价 D，&lt;8 半价 D×50%
- 月度：`(全价+半价) × (50% + 50%×E)`，口径甲
- 缺 `lesson_sessions` 的日报日 → 该日课时费 **按 0 计**（非兜底总节数）
- 样例为虚构教练，**不含真实薪资隐私**

## 生产接入（待批准）

- 建议只改 `html/salary_content.html`
- API 已有：`GET /api/salary/session-fee-detail`
- 详见补丁包 `patch_notes.md`；**本次未 SSH 部署**

## 验证

浏览器打开 `salary_lesson_detail_mock.html`；顶栏含「估算预览 · 待总部复核」。

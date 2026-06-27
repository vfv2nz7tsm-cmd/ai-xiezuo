---
title: SaaS 化方向与模块权限
date: 2026-06-04
type: changelog
tags:
  - 技术系统
---

# SaaS 化方向与模块权限

## 一句话结论

长期目标是把鲸锐日报 V2 演进为 **多租户 SaaS**；当前 V3 模块按 **花名册岗位** 做权限，**物资入口仅校长**，**出库由 HR（石曼）审批**，考勤仍全员可用。

## 产品原则（老板 2026-06-04）

| 模块 | 谁用 | 流程 |
|------|------|------|
| 日报提报 | 教练 / 顾问 / 校长 | 按花名册身份进对应页 |
| 考勤 | 全员入口可见 | 请假 → 校长 → 总经理 → HR 归档（已有） |
| **物资** | **仅校长**（入口 + 入库 + 出库申请） | 校长录入入库、提交出库申请 → **HR 经理审批** |
| 物资盘点 | 校长填报；HR 开/关周期 | 与入库分工一致 |
| 总控台 / 汇总 | 总部 token | 含物资 Tab，供 HR/总部 |

**不做：** 在 `entry.html` 给教练/顾问展示物资卡片。

## SaaS 演进（备忘）

1. **租户**：一集团多校区 → 未来 `tenant_id` + 校区隔离
2. **身份**：企微 OAuth + 花名册绑定（`wecom_auth.py` 已铺）替代 localStorage 自选身份
3. **RBAC**：角色表 `principal | coach | consult | hr | gm` + 模块 ACL（inventory / attendance / report）
4. **审批流**：配置化（物资、请假、日后采购）而非写死在页面下拉
5. **门户**：`jrsport.cn/` 对外品牌页，工具走 `/entry.html` 等（见 [[jrsport轻量门户结构清单]]）

## 生产实现（2026-06-04）

- `html/entry.html`：`renderExtraFeatures()`，仅 `identity.roles` 含 `principal` 显示物资
- `routes/inventory.py`：花名册校验 `_assert_principal` / `_assert_hr`
- `html/inventory_in.html`：操作人文案改为「校区校长」
- 回滚：`*.bak.rbac_20260604`

## 验证

- smoke_test 17 项通过
- 非校长 POST `/api/inventory/in` → 403
- 校长身份在 entry 可见物资卡片

## 成品路径

- 补丁暂存：`~/Desktop/AI工作台/暂存/jrsport-rbac_20260604/`

---
name: jingrui-xiaomai-readonly
description: Analyze Jingrui Xiaomai API requirements, request parameters, reconciliation logic, student/order/hour-consumption data, and read-only integration plans. Use for 小麦 API, xiaomai,学生,订单,课消,库存课时,营收核对,or API 排查.
---

# Jingrui Xiaomai Read-Only

Use this skill to reason about Xiaomai API integration and reconciliation. This Claude desktop skill must remain read-only and must not ask for API credentials.

## Verified Rules

Use these rules when drafting requests, reviews, or troubleshooting steps:

1. Use `requests.post(..., json=params)`.
2. Sign sorted parameters excluding `sign`.
3. Use RSA2 / SHA256 / PKCS1_v1_5, then Base64.
4. Use `current` and `size` for pagination.
5. Use `createStart` and `createEnd` in milliseconds for order date filtering.
6. Use `checkedDateStart` and `checkedDateEnd` for hour-consumption query windows.
7. Do not use `pageNo/pageSize`.
8. Do not rely on `checkedDate` as the real class date unless Xiaomai confirms the field meaning.
9. Treat course inventory/balance numbers as estimated or reconciliation-only, not official authoritative balance.
10. Do not request or expose Xiaomai app keys, private keys, config files, or secure paths.

## Suitable Tasks

- Design a read-only sync or reconciliation plan.
- Review whether a Xiaomai query uses the right pagination or date fields.
- Explain why daily consumption should still come from the daily report system.
- Draft field mapping, validation checklist, or SQL table schema.
- Create a conservative wording for reports that include estimated class balances.

## Output Template

Use this structure:

1. **结论**
2. **可确认的数据**
3. **不能当真值的数据**
4. **推荐接口与字段**
5. **分页和时间筛选**
6. **核对口径**
7. **风险**
8. **给 Cursor/Codex 的只读验证命令或伪代码**

## Safety Rules

- Do not write code that sends write-method API calls.
- If a real API test is needed, ask Cursor/Codex to use the existing secure server config.
- Do not ask the user to paste private keys or app secrets.
- Do not present estimated balance as official balance.


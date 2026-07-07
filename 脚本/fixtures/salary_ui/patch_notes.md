# 薪酬课时费逐节明细 UI · 接入说明（提案，未部署）

> 本地补丁包：`暂存/salary_lesson_detail_ui_patch_20260701/`  
> 生成日期：2026-07-01  
> **本文件仅为接入建议，执行前须老板批准 + 备份 + smoke + 浏览器实测。**

---

## 1. 本地现状

| 资源 | 路径 | 说明 |
|------|------|------|
| 后端 API（镜像） | `00-每日入口/鲸锐体育资料库/技术系统/01_日报系统/patches/salary.py` | 含 `_session_fee_detail`、`GET /api/salary/session-fee-detail` |
| 前端 HTML（归档） | `暂存/归档/20260609_课时明细/coach-lesson-sessions_20260609/salary_content.html` | 有基础「明细」弹层，缺 D/E 强调与风险文案 |
| 生产 HTML | **本机无当前镜像** | 真源在 `81.70.174.77:/opt/jingrui-daily-v2/html/salary_content.html`（只读参考，本次未拉取） |
| 课节计算 | `tools/lesson_sessions.py`（生产） | `SETTLEMENT_FULL_THRESHOLD=8`，`session_unit_fee` |

**结论：** 本次只交本地 `DESIGN.md` + `salary_lesson_detail_mock.html` + 本文件；**不擅自 SSH 写生产**。

---

## 2. 建议修改的生产文件

### 2.1 必改（UI）

| 文件 | 改动要点 |
|------|----------|
| `html/salary_content.html` | ① 全局横幅「估算预览，待总部复核」② 明细弹层增加 D/E/全价半价汇总卡 ③ 缺 `lesson_sessions` 红色风险条（明确按 0 计）④ 逐节表 settlement_count&lt;8 行内提示 ⑤ `confirmed`/`locked` 只读横幅 |

参考实现：本包 `salary_lesson_detail_mock.html` 中 `.preview-banner`、`.metric-grid`、`.risk-missing`、`.row-half` 等结构与样式。

### 2.2 可选（增强，非必须）

| 文件 | 改动 |
|------|------|
| `routes/salary.py` | 在 `_session_fee_detail` 增加 `missing_lesson_sessions_lesson_count`（缺明细日的 lessons 合计），便于 UI 显示「约损失 N 节」；**当前 API 已够用，可二期** |
| `html/salary.html` | 若外壳与 content 分离，确认 `_content.html` 注入路径一致 |

### 2.3 不需改

- `tools/lesson_sessions.py` — 计价逻辑已正确
- `app.py` — 路由已注册
- 数据库 schema

---

## 3. API 依赖

### 3.1 列表内嵌（现有）

`GET /api/salary/list?month=YYYY-MM` 每条 coach 记录的 `session_fee_detail` 对象（重算时写入），字段同 `DESIGN.md` 汇总层 + `sessions[]`。

### 3.2 独立查询（现有）

```
GET /api/salary/session-fee-detail?month=2026-06&campus=阅海校区&name=卜涛
```

| 参数 | 必填 |
|------|------|
| `month` | 否，默认当月 |
| `campus` | 是 |
| `name` | 是 |

鉴权：总部企微 session（`jr_session`）；**不用** `?token=`。

响应关键字段（JSON）：

```json
{
  "success": true,
  "unit_rate": 80,
  "consume_rate_coef": 1.0,
  "consume_rate": 0.86,
  "base_fee_total": 960,
  "session_fee_total": 960,
  "full_session_count": 10,
  "half_session_count": 2,
  "fee_formula_label": "基础 ∑960 元 × (50% + 50%×1.0) = 960 元（消课率 86%）",
  "missing_lesson_sessions_dates": ["2026-06-03"],
  "sessions": [ { "settlement_count": 6, "settlement_label": "半价", ... } ]
}
```

前端弹层优先用列表内 `session_fee_detail`；若为空可 fallback 调 `session-fee-detail`（可选优化）。

---

## 4. 建议部署步骤（将来执行）

```bash
# 1. 备份（生产）
ssh root@81.70.174.77 'cp /opt/jingrui-daily-v2/html/salary_content.html \
  /opt/jingrui-daily-v2/html/salary_content.html.bak.lesson_detail_ui_$(date +%Y%m%d_%H%M%S)'

# 2. 上传改好的 salary_content.html（示例）
# scp 本地改稿 root@81.70.174.77:/opt/jingrui-daily-v2/html/salary_content.html

# 3. 静态文件无需 restart；若改了 routes/salary.py 则：
# ssh root@81.70.174.77 'systemctl restart daily-report'

# 4. Smoke
ssh root@81.70.174.77 'bash /opt/jingrui-daily-v2/tools/smoke_test.sh'

# 5. API 抽测（需总部 cookie，示例仅结构）
curl -sS 'https://jrsport.cn/api/salary/session-fee-detail?month=2026-06&campus=阅海校区&name=示例' \
  -H 'Cookie: jr_session=...' | python3 -m json.tool | head -40
```

### 浏览器验收

1. 企微总部登录 → 薪酬页 → 选 2026-06
2. 任教练点「明细」→ 见 D/E 卡、全价/半价统计
3. 选已知缺明细教练 → 红色风险条 + 日期列表
4. 半价行 settlement_count&lt;8 有提示
5. 已复核月份：编辑按钮 disabled，横幅「已复核/已锁定」

---

## 5. 回滚

```bash
ssh root@81.70.174.77 'cp /opt/jingrui-daily-v2/html/salary_content.html.bak.lesson_detail_ui_* \
  /opt/jingrui-daily-v2/html/salary_content.html'
```

---

## 6. 关联文档

- `DESIGN.md`（本包）
- `02-AI上下文包/cursor-business-context.md` — 课时费口径甲
- `Obsidian知识库/鲸锐体育/薪酬绩效/教练职级单价全区统一.md`
- `Obsidian知识库/鲸锐体育/日报系统/课时费制度对齐与缺报治理方案.md`
- `agent_memory/bugs.md` — 缺 lesson_sessions 风险

---

## 7. 本次交付物

```
暂存/salary_lesson_detail_ui_patch_20260701/
├── DESIGN.md
├── patch_notes.md          ← 本文件
└── salary_lesson_detail_mock.html
```

**未部署生产。**

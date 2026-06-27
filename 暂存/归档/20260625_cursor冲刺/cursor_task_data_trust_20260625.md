# Cursor 执行任务：汇总页口径声明 + 缺报置顶

> **执行方式：** 复制本文件全部内容发给 Cursor，它会按顺序完成所有改动。

---

## 任务目标

让老板看汇总页时知道哪些数字可信、哪些是估算，缺报情况一眼可见。

---

## 一、核心改动点（4项）

1. **核心指标加口径标签**（summary.html / summary_report.html）
2. **首屏缺报卡片**（summary.html 顶部）
3. **新增缺报详情 API**（新建 routes/report_status.py）
4. **小麦数据加置信度说明**（xiaomai_dashboard_content.html）

---

## 二、详细实施步骤

### 步骤 1：备份原文件

```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && cp summary.html summary.html.bak.data_trust_20260625'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && cp summary_report.html summary_report.html.bak.data_trust_20260625'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && cp xiaomai_dashboard_content.html xiaomai_dashboard_content.html.bak.data_trust_20260625'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && cp __init__.py __init__.py.bak.report_status_20260625'
```

---

### 步骤 2：新建缺报详情 API

**新建文件：** `ssh root@81.70.174.77` 上的 `/opt/jingrui-daily-v2/routes/report_status.py`

**完整代码：**

```python
"""缺报状态 API - 用于汇总页缺报卡片"""
import sqlite3
from datetime import datetime
from route_table import register_route


def _connect_jingrui():
    conn = sqlite3.connect("/opt/jingrui-daily-v2/jingrui.db", timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _connect_reports():
    conn = sqlite3.connect("/opt/jingrui-daily-v2/data/reports.sqlite3", timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


@register_route("GET", "/api/report-status/missing")
def report_status_missing(http, params):
    """返回指定日期的缺报情况"""
    date = (params.get("date", [""])[0] or "").strip() or datetime.now().strftime("%Y-%m-%d")
    
    with _connect_jingrui() as conn:
        # 应报人员
        expected = conn.execute("""
            SELECT campus, name, role, position 
            FROM staff_members 
            WHERE status='active' AND need_report=1 
              AND role IN ('coach','consult','principal')
            ORDER BY campus, role, name
        """).fetchall()
    
    with _connect_reports() as conn_reports:
        # 已提交
        submitted_keys = set(
            (r["campus"], r["name"], r["type"]) 
            for r in conn_reports.execute(
                "SELECT campus, name, type FROM reports WHERE date=?", (date,)
            ).fetchall()
        )
    
    # 缺报列表
    missing = []
    by_role = {
        "coach": {"expected": 0, "missing": 0},
        "consult": {"expected": 0, "missing": 0},
        "principal": {"expected": 0, "missing": 0}
    }
    
    for p in expected:
        by_role[p["role"]]["expected"] += 1
        if (p["campus"], p["name"], p["role"]) not in submitted_keys:
            missing.append({
                "campus": p["campus"],
                "name": p["name"],
                "role": p["role"],
                "position": p["position"] or p["role"]
            })
            by_role[p["role"]]["missing"] += 1
    
    total = len(expected)
    missing_count = len(missing)
    
    http.send_json({
        "success": True,
        "date": date,
        "total_expected": total,
        "submitted": total - missing_count,
        "missing": missing_count,
        "missing_rate": round(missing_count / total, 2) if total > 0 else 0,
        "by_role": by_role,
        "missing_list": missing[:20]  # 最多返回20条
    })
```

---

### 步骤 3：注册新路由

**修改文件：** `/opt/jingrui-daily-v2/routes/__init__.py`

**在文件末尾已有的 import 列表中加一行：**

```python
from . import report_status  # noqa: F401  # report missing status
```

**位置参考：** 找到类似 `from . import ops_alerts` 的行，在其下方加上面这行。

---

### 步骤 4：修改 summary.html（核心改动）

**文件：** `/opt/jingrui-daily-v2/html/summary.html`

#### 4.1 在 `<style>` 块末尾追加 CSS：

```css
/* 数据来源标签 */
.source-tag {
  display: inline-block;
  padding: 2px 6px;
  border-radius: 10px;
  font-size: 10px;
  margin-left: 6px;
  font-weight: 500;
  vertical-align: middle;
}
.source-tag.human {
  background: oklch(93% 0.06 150);
  color: oklch(45% 0.14 150);
}
.source-tag.estimate {
  background: oklch(95% 0.05 50);
  color: oklch(52% 0.13 50);
}
.source-tag.xiaomai {
  background: oklch(94% 0.05 220);
  color: oklch(50% 0.12 220);
}

/* 缺报提醒卡片 */
.missing-alert {
  background: oklch(97% 0.02 30);
  border-left: 4px solid oklch(55% 0.15 30);
  border-radius: 8px;
  padding: 14px 16px;
  margin-bottom: 16px;
  display: none;
}
.missing-alert.show {
  display: block;
}
.missing-alert .alert-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 10px;
}
.missing-alert .alert-header .count {
  background: oklch(55% 0.15 30);
  color: white;
  padding: 1px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-left: auto;
}
.missing-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  font-size: 12px;
  margin-bottom: 8px;
}
.missing-item {
  background: white;
  padding: 4px 10px;
  border-radius: 12px;
  color: var(--fg-muted);
}
.detail-link {
  display: inline-block;
  font-size: 12px;
  color: oklch(50% 0.13 30);
  text-decoration: none;
}
.detail-link:hover {
  text-decoration: underline;
}
```

#### 4.2 在日期选择器下方、汇总表上方插入缺报卡片 HTML：

**找到类似这样的位置：** `<div class="date-selector">` 或 `<select id="dateSelect">` 所在区块的**后面**

**插入以下 HTML：**

```html
<!-- 缺报提醒卡片 -->
<div class="missing-alert" id="missingAlert">
  <div class="alert-header">
    <span class="icon">⚠️</span>
    <span class="title">今日缺报提醒</span>
    <span class="count" id="missingCount">0</span>
  </div>
  <div class="alert-body">
    <div class="missing-list" id="missingList"></div>
    <a href="/summary.html#quality" class="detail-link">查看详情与催办 →</a>
  </div>
</div>
```

#### 4.3 在 `<script>` 块中加载缺报数据

**找到现有的日期切换或初始化函数（通常叫 `loadData` 或 `init` 之类），在其中加入：**

```javascript
// 加载缺报数据
async function loadMissingReports(date) {
  try {
    const res = await fetch(`/api/report-status/missing?date=${date}`, {credentials: 'include'});
    const data = await res.json();
    
    if (data.success && data.missing > 0) {
      document.getElementById('missingCount').textContent = data.missing;
      
      const listHTML = data.missing_list.slice(0, 10).map(p => 
        `<span class="missing-item">${p.campus} ${p.name}</span>`
      ).join('');
      document.getElementById('missingList').innerHTML = listHTML;
      
      document.getElementById('missingAlert').classList.add('show');
    } else {
      document.getElementById('missingAlert').classList.remove('show');
    }
  } catch (e) {
    console.warn('加载缺报数据失败:', e);
  }
}

// 在日期切换时调用（找到日期选择器的 change 事件处理函数，加入下面这行）
// loadMissingReports(selectedDate);
```

**注意：** 将 `loadMissingReports(selectedDate)` 加到现有的日期切换逻辑中，确保切换日期时自动更新缺报卡片。

#### 4.4 给关键指标加口径标签

**找到显示消课、营收、新签等数字的地方（通常是 `<td>` 或 `<div class="value">`），在数字后面加上对应标签：**

**示例：**

```html
<!-- 原代码：-->
<td class="value">12.8万</td>

<!-- 改为：-->
<td class="value">12.8万<span class="source-tag human">人工填报</span></td>
```

**标注规则：**
- 消课、营收、新签、续费（来自日报） → `<span class="source-tag human">人工填报</span>`
- 小麦课耗 → `<span class="source-tag xiaomai">小麦同步</span>`
- 小麦库存课时 → `<span class="source-tag estimate">估算口径</span>`

**提示：** 不是每个数字都要加，只加**核心业绩指标**即可（每个校区的消课、营收、新签行）。

---

### 步骤 5：修改 summary_report.html

**文件：** `/opt/jingrui-daily-v2/html/summary_report.html`

**改动内容：** 与 summary.html 类似，只需加 CSS（步骤 4.1）和给关键指标加标签（步骤 4.4），**不需要**缺报卡片（因为这个页面是打印版）。

---

### 步骤 6：修改 xiaomai_dashboard_content.html

**文件：** `/opt/jingrui-daily-v2/html/xiaomai_dashboard_content.html`

#### 6.1 在 `<style>` 块末尾追加：

```css
.data-note {
  background: oklch(96% 0.02 220);
  border-radius: 6px;
  padding: 10px 12px;
  margin-top: 12px;
  font-size: 12px;
  color: var(--fg-muted);
  display: flex;
  gap: 8px;
  align-items: start;
}
.data-note code {
  background: oklch(92% 0.03 220);
  padding: 1px 4px;
  border-radius: 3px;
  font-family: var(--font-mono, monospace);
  font-size: 11px;
}
```

#### 6.2 在课耗卡片或库存卡片下方插入说明：

**找到显示"本月课耗"或"库存课时"的区块，在其末尾加：**

```html
<div class="data-note">
  <span class="icon">ℹ️</span>
  <span class="text">
    <strong>数据说明：</strong>
    课耗日期为小麦 <code>checkedDate</code>，可能与实际上课日期有偏移；
    库存课时为估算口径，不包含早期引流课包，仅供参考。
  </span>
</div>
```

---

### 步骤 7：重启服务并验证

#### 7.1 重启服务

```bash
ssh root@81.70.174.77 'systemctl restart daily-report.service && sleep 2 && curl -sS http://127.0.0.1:8898/health'
```

**期望输出：** `{"success": true, "status": "healthy", "version": "v2"}`

#### 7.2 验证新 API

```bash
ssh root@81.70.174.77 'curl -sS "http://127.0.0.1:8898/api/report-status/missing?date=2026-06-25" | python3 -m json.tool | head -30'
```

**期望输出：** JSON 结构包含 `success: true`、`missing`、`missing_list` 等字段

#### 7.3 smoke test

```bash
ssh root@81.70.174.77 'bash /opt/jingrui-daily-v2/tools/smoke_test.sh'
```

**期望：** 所有接口正常返回（17个 API + 若干 HTML 页面）

#### 7.4 浏览器人工验证

- 打开 `https://jrsport.cn/summary.html`
  - 检查首屏是否显示缺报卡片（如当天有缺报）
  - 检查核心指标是否有口径标签
- 打开 `https://jrsport.cn/xiaomai_dashboard.html`
  - 检查数据说明脚注是否显示

---

## 三、完成后写 work_log

**追加到：** `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`

```markdown

---

## 2026-06-25 汇总页口径声明 + 缺报置顶

**做了什么**
- 修改 `summary.html` / `summary_report.html`：核心指标加口径标签（人工填报 / 小麦同步 / 估算口径）
- 修改 `summary.html`：首屏新增缺报卡片，显示今日缺报人数和名单
- 新增 `routes/report_status.py`：`/api/report-status/missing` 端点
- 修改 `xiaomai_dashboard_content.html`：课耗/库存数据加置信度说明
- 更新 `routes/__init__.py`：注册 report_status 路由

**验证**
- 新 API `/api/report-status/missing?date=2026-06-25` 正常返回缺报数据
- smoke test 17个接口 + HTML 页面全通过
- 浏览器验证：口径标签、缺报卡片、小麦脚注均正常显示

**改动文件**
- 修改：`html/summary.html`、`html/summary_report.html`、`html/xiaomai_dashboard_content.html`、`routes/__init__.py`
- 新增：`routes/report_status.py`
- 备份：`.bak.data_trust_20260625` / `.bak.report_status_20260625`

**可回滚**
```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary.html.bak.data_trust_20260625 summary.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary_report.html.bak.data_trust_20260625 summary_report.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv xiaomai_dashboard_content.html.bak.data_trust_20260625 xiaomai_dashboard_content.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv __init__.py.bak.report_status_20260625 __init__.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && rm report_status.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```
```

---

## 四、如有问题立即回滚

```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary.html.bak.data_trust_20260625 summary.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary_report.html.bak.data_trust_20260625 summary_report.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv xiaomai_dashboard_content.html.bak.data_trust_20260625 xiaomai_dashboard_content.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv __init__.py.bak.report_status_20260625 __init__.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && rm report_status.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```

---

## 五、改动文件清单（供参考）

| 文件 | 改动类型 | 备份命名 |
|---|---|---|
| `html/summary.html` | 修改 | `.bak.data_trust_20260625` |
| `html/summary_report.html` | 修改 | `.bak.data_trust_20260625` |
| `html/xiaomai_dashboard_content.html` | 修改 | `.bak.data_trust_20260625` |
| `routes/report_status.py` | 新增 | — |
| `routes/__init__.py` | 修改 | `.bak.report_status_20260625` |

---

**任务完成标准：** 浏览器打开 summary.html 能看到缺报卡片和口径标签，smoke test 全通过。

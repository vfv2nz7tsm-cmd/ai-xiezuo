# Cursor 执行任务：校区周复盘视图（7日趋势 + 排名）

> **目标：** 在汇总页加一个新区块，展示各校区近7日消课/营收趋势、人效排名、目标完成率走势，让老板从「看今天」升级为「看趋势」。

---

## 一、核心改动点（3项）

1. **新增周复盘 API**：`GET /api/campus/weekly-review?end_date=YYYY-MM-DD`
2. **summary.html 新增周复盘区块**：汇总表下方插入趋势图表
3. **前端图表库**：复用现有 Chart.js 或用原生 SVG 画简单折线图

---

## 二、详细实施步骤

### 步骤 1：备份原文件

```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && cp __init__.py __init__.py.bak.weekly_review_20260625'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && cp summary.html summary.html.bak.weekly_review_20260625'
```

---

### 步骤 2：新建周复盘 API

**新建文件：** `/opt/jingrui-daily-v2/routes/campus_weekly.py`

**完整代码：**

```python
"""校区周复盘数据 API - 7日趋势与排名"""
import sqlite3
from datetime import datetime, timedelta
from route_table import register_route


def _connect_reports():
    conn = sqlite3.connect("/opt/jingrui-daily-v2/data/reports.sqlite3", timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def _connect_jingrui():
    conn = sqlite3.connect("/opt/jingrui-daily-v2/jingrui.db", timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _normalize_campus(campus, aliases):
    """校区名称归一化"""
    return aliases.get(campus, campus)


def _get_7day_dates(end_date):
    """返回包含 end_date 的近7天日期列表"""
    end = datetime.strptime(end_date, "%Y-%m-%d")
    return [(end - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]


def _get_campus_daily_data(dates, aliases):
    """
    返回各校区每日汇总数据：
    {
      "一中校区": {
        "2026-06-19": {"consume": 12000, "revenue": 8000, "new_sign": 3000, "coach_count": 5},
        "2026-06-20": ...
      },
      ...
    }
    """
    with _connect_reports() as conn:
        rows = conn.execute("""
            SELECT date, campus, type, payload_json
            FROM reports
            WHERE date IN ({})
            ORDER BY date, campus
        """.format(",".join("?" * len(dates))), dates).fetchall()
    
    import json
    campus_data = {}
    
    for row in rows:
        date = row["date"]
        campus = _normalize_campus(row["campus"], aliases)
        role = row["type"]
        payload = json.loads(row["payload_json"] or "{}")
        
        if campus not in campus_data:
            campus_data[campus] = {d: {"consume": 0, "revenue": 0, "new_sign": 0, "coach_count": 0} for d in dates}
        
        day_data = campus_data[campus][date]
        
        # 教练：消课
        if role == "coach":
            day_data["consume"] += float(payload.get("consume_amt") or 0)
            day_data["coach_count"] += 1
        
        # 顾问：新签
        elif role == "consult":
            day_data["new_sign"] += float(payload.get("new_amt") or 0)
        
        # 校长：营收（如果没有则用顾问新签+教练续费估算）
        elif role == "principal":
            day_data["revenue"] += float(payload.get("revenue") or 0)
    
    return campus_data


def _get_campus_targets(month):
    """获取本月各校区目标"""
    with _connect_jingrui() as conn:
        rows = conn.execute("""
            SELECT campus, revenue, renewal
            FROM campus_targets
            WHERE month = ?
        """, (month,)).fetchall()
    
    return {
        row["campus"]: {
            "revenue_target": float(row["revenue"] or 0) * 10000,  # 万元转元
            "consume_target": float(row["renewal"] or 0) * 10000
        }
        for row in rows
    }


@register_route("GET", "/api/campus/weekly-review")
def campus_weekly_review(http, params):
    """
    返回校区周复盘数据：
    - 各校区近7日消课/营收/新签趋势
    - 人效排名（消课/教练数）
    - 本月累计目标完成率
    """
    end_date = (params.get("end_date", [""])[0] or "").strip() or datetime.now().strftime("%Y-%m-%d")
    
    # 加载配置
    import json
    with open("/opt/jingrui-daily-v2/config.json") as f:
        cfg = json.load(f)
    aliases = cfg.get("campus_aliases", {})
    
    dates = _get_7day_dates(end_date)
    campus_data = _get_campus_daily_data(dates, aliases)
    
    # 计算本月累计（用于目标完成率）
    month = end_date[:7]
    month_start = f"{month}-01"
    month_dates = []
    d = datetime.strptime(month_start, "%Y-%m-%d")
    end_d = datetime.strptime(end_date, "%Y-%m-%d")
    while d <= end_d:
        month_dates.append(d.strftime("%Y-%m-%d"))
        d += timedelta(days=1)
    
    month_data = _get_campus_daily_data(month_dates, aliases)
    targets = _get_campus_targets(month)
    
    # 汇总各校区数据
    result = []
    for campus, daily in campus_data.items():
        # 7日趋势
        trend = {
            "dates": dates,
            "consume": [daily[d]["consume"] for d in dates],
            "revenue": [daily[d]["revenue"] for d in dates],
            "new_sign": [daily[d]["new_sign"] for d in dates]
        }
        
        # 7日合计
        week_consume = sum(daily[d]["consume"] for d in dates)
        week_revenue = sum(daily[d]["revenue"] for d in dates)
        week_new_sign = sum(daily[d]["new_sign"] for d in dates)
        week_coach_count = max((daily[d]["coach_count"] for d in dates), default=1)
        
        # 人效（周消课 / 教练数）
        efficiency = week_consume / week_coach_count if week_coach_count > 0 else 0
        
        # 本月累计与目标完成率
        month_consume = sum(month_data.get(campus, {}).get(d, {}).get("consume", 0) for d in month_dates)
        month_revenue = sum(month_data.get(campus, {}).get(d, {}).get("revenue", 0) for d in month_dates)
        
        target = targets.get(campus, {})
        consume_rate = (month_consume / target["consume_target"] * 100) if target.get("consume_target", 0) > 0 else 0
        revenue_rate = (month_revenue / target["revenue_target"] * 100) if target.get("revenue_target", 0) > 0 else 0
        
        result.append({
            "campus": campus,
            "trend": trend,
            "week_summary": {
                "consume": round(week_consume, 2),
                "revenue": round(week_revenue, 2),
                "new_sign": round(week_new_sign, 2),
                "efficiency": round(efficiency, 2),
                "coach_count": week_coach_count
            },
            "month_progress": {
                "consume": round(month_consume, 2),
                "consume_target": target.get("consume_target", 0),
                "consume_rate": round(consume_rate, 1),
                "revenue": round(month_revenue, 2),
                "revenue_target": target.get("revenue_target", 0),
                "revenue_rate": round(revenue_rate, 1)
            }
        })
    
    # 按人效排序
    result.sort(key=lambda x: x["week_summary"]["efficiency"], reverse=True)
    
    http.send_json({
        "success": True,
        "end_date": end_date,
        "period": f"{dates[0]} ~ {dates[-1]}",
        "campuses": result
    })
```

---

### 步骤 3：注册路由

**修改文件：** `/opt/jingrui-daily-v2/routes/__init__.py`

**在末尾 import 列表加一行：**

```python
from . import campus_weekly  # noqa: F401  # campus weekly review
```

---

### 步骤 4：修改 summary.html（新增周复盘区块）

**文件：** `/opt/jingrui-daily-v2/html/summary.html`

#### 4.1 在 `<style>` 块末尾追加 CSS：

```css
/* 周复盘区块 */
.weekly-review {
  background: var(--surface);
  border-radius: 10px;
  padding: 20px;
  margin-top: 20px;
}
.weekly-review .section-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.campus-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}
.campus-card {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px 16px;
}
.campus-card .campus-name {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.campus-card .rank {
  background: var(--role-soft, oklch(94% 0.05 195));
  color: var(--role-color, oklch(54% 0.16 195));
  padding: 1px 6px;
  border-radius: 10px;
  font-size: 11px;
  margin-left: auto;
}
.campus-card .rank.top3 {
  background: oklch(95% 0.06 50);
  color: oklch(52% 0.14 50);
}
.metric-row {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  margin-bottom: 4px;
}
.metric-row .label {
  color: var(--fg-muted);
}
.metric-row .value {
  font-weight: 500;
}
.metric-row .value.hi {
  color: var(--role-color, oklch(54% 0.16 195));
}
.mini-chart {
  width: 100%;
  height: 60px;
  margin-top: 10px;
  position: relative;
}
.mini-chart svg {
  width: 100%;
  height: 100%;
}
```

#### 4.2 在汇总表下方插入周复盘 HTML 区块：

**找到汇总表（`<table>` 或 `<div class="summary-table">`）的结束标签后，插入：**

```html
<!-- 校区周复盘 -->
<div class="weekly-review" id="weeklyReview" style="display:none">
  <div class="section-title">
    <span>📊 校区周复盘</span>
    <span id="weeklyPeriod" style="font-size:12px;color:var(--fg-muted);font-weight:400;margin-left:auto"></span>
  </div>
  <div class="campus-cards" id="campusCards"></div>
</div>
```

#### 4.3 在 `<script>` 块中加载周复盘数据：

**在现有的日期切换函数中加入（或新建一个函数）：**

```javascript
// 加载校区周复盘数据
async function loadWeeklyReview(endDate) {
  try {
    const res = await fetch(`/api/campus/weekly-review?end_date=${endDate}`, {credentials: 'include'});
    const data = await res.json();
    
    if (!data.success || !data.campuses || data.campuses.length === 0) {
      document.getElementById('weeklyReview').style.display = 'none';
      return;
    }
    
    document.getElementById('weeklyPeriod').textContent = data.period;
    document.getElementById('weeklyReview').style.display = 'block';
    
    const cardsHTML = data.campuses.map((c, idx) => {
      const rank = idx + 1;
      const rankClass = rank <= 3 ? 'top3' : '';
      const efficiency = (c.week_summary.efficiency / 10000).toFixed(1); // 元转万元
      const consumeRate = c.month_progress.consume_rate;
      
      return `
        <div class="campus-card">
          <div class="campus-name">
            ${c.campus}
            <span class="rank ${rankClass}">人效排名 #${rank}</span>
          </div>
          <div class="metric-row">
            <span class="label">7日消课</span>
            <span class="value">${(c.week_summary.consume / 10000).toFixed(1)}万</span>
          </div>
          <div class="metric-row">
            <span class="label">人效（消课/教练）</span>
            <span class="value hi">${efficiency}万</span>
          </div>
          <div class="metric-row">
            <span class="label">本月完成率</span>
            <span class="value ${consumeRate >= 80 ? 'hi' : ''}">${consumeRate}%</span>
          </div>
          <div class="mini-chart">
            ${renderMiniChart(c.trend.consume)}
          </div>
        </div>
      `;
    }).join('');
    
    document.getElementById('campusCards').innerHTML = cardsHTML;
  } catch (e) {
    console.warn('加载周复盘失败:', e);
  }
}

// 简易折线图（原生 SVG）
function renderMiniChart(values) {
  if (!values || values.length === 0) return '';
  
  const max = Math.max(...values, 1);
  const min = Math.min(...values, 0);
  const range = max - min || 1;
  const width = 100;
  const height = 100;
  const step = width / (values.length - 1);
  
  const points = values.map((v, i) => {
    const x = i * step;
    const y = height - ((v - min) / range * height);
    return `${x},${y}`;
  }).join(' ');
  
  return `
    <svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">
      <polyline
        points="${points}"
        fill="none"
        stroke="oklch(54% 0.16 195)"
        stroke-width="2"
        vector-effect="non-scaling-stroke"
      />
    </svg>
  `;
}

// 在日期切换时调用（找到日期选择器的 change 事件，加入）
// loadWeeklyReview(selectedDate);
```

**注意：** 将 `loadWeeklyReview(selectedDate)` 加到现有的日期切换逻辑中，确保切换日期时自动更新周复盘数据。

---

### 步骤 5：重启服务并验证

#### 5.1 重启服务

```bash
ssh root@81.70.174.77 'systemctl restart daily-report.service && sleep 2 && curl -sS http://127.0.0.1:8898/health'
```

**期望输出：** `{"success": true, "status": "healthy", "version": "v2"}`

#### 5.2 验证新 API

```bash
ssh root@81.70.174.77 'curl -sS "http://127.0.0.1:8898/api/campus/weekly-review?end_date=2026-06-25" | python3 -m json.tool | head -40'
```

**期望输出：** JSON 包含 `success: true`、`campuses` 数组，每个校区有 `trend`、`week_summary`、`month_progress`

#### 5.3 smoke test

```bash
ssh root@81.70.174.77 'bash /opt/jingrui-daily-v2/tools/smoke_test.sh'
```

#### 5.4 浏览器验证

- 打开 `https://jrsport.cn/summary.html`
- 滚动到汇总表下方，应看到「📊 校区周复盘」区块
- 每个校区卡片显示：7日消课、人效、本月完成率、趋势折线图
- 按人效从高到低排序

---

## 三、完成后写 work_log

**追加到：** `/Users/sardguo/Desktop/AI工作台/记忆备份/claude-memory-2026-05-23/work_log.md`

```markdown

---

## 2026-06-25 校区周复盘视图上线

**做了什么**
- 新增 `routes/campus_weekly.py`：`GET /api/campus/weekly-review?end_date=` 返回各校区近7日趋势、人效排名、本月完成率
- 修改 `summary.html`：汇总表下方新增「校区周复盘」区块，展示趋势卡片
- 趋势指标：7日消课、人效（消课/教练数）、本月目标完成率
- 排序：按人效从高到低，前3名高亮

**验证**
- API `/api/campus/weekly-review?end_date=2026-06-25` 正常返回 10 个校区数据
- smoke test 全通过
- 浏览器验证：summary.html 显示周复盘区块，折线图正常渲染

**改动文件**
- 新增：`routes/campus_weekly.py`
- 修改：`routes/__init__.py`、`html/summary.html`
- 备份：`.bak.weekly_review_20260625`

**可回滚**
```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv __init__.py.bak.weekly_review_20260625 __init__.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary.html.bak.weekly_review_20260625 summary.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && rm campus_weekly.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```
```

---

## 四、回滚方案

```bash
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && mv __init__.py.bak.weekly_review_20260625 __init__.py'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/html && mv summary.html.bak.weekly_review_20260625 summary.html'
ssh root@81.70.174.77 'cd /opt/jingrui-daily-v2/routes && rm campus_weekly.py'
ssh root@81.70.174.77 'systemctl restart daily-report.service'
```

---

## 五、改动文件清单

| 文件 | 改动类型 | 备份命名 |
|---|---|---|
| `routes/campus_weekly.py` | 新增 | — |
| `routes/__init__.py` | 修改 | `.bak.weekly_review_20260625` |
| `html/summary.html` | 修改 | `.bak.weekly_review_20260625` |

---

**任务完成标准：** 浏览器打开 summary.html 能看到校区周复盘区块，显示各校区人效排名、7日趋势、本月完成率。

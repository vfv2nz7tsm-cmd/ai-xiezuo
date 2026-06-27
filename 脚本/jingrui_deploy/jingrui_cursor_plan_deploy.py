#!/usr/bin/env python3
"""鲸锐日报 Cursor 执行落地方案 — 生产部署脚本"""
import re
import shutil
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
HTML = BASE / "html"
STATIC = HTML / "static"
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

DESIGN_TOKENS = """/* 鲸锐体育 · 共享设计令牌 v1 */
:root {
  --bg:        oklch(98% 0.005 250);
  --bg-soft:   oklch(96.5% 0.008 250);
  --surface:   oklch(100% 0 0);
  --surface-2: oklch(98.5% 0.006 250);
  --fg:        oklch(20% 0.025 255);
  --fg-soft:   oklch(35% 0.022 255);
  --muted:     oklch(52% 0.018 255);
  --muted-2:   oklch(68% 0.012 255);
  --border:    oklch(91% 0.008 250);
  --border-strong: oklch(82% 0.012 250);

  --brand:        oklch(42% 0.14 250);
  --brand-soft:   oklch(94% 0.04 250);
  --brand-strong: oklch(34% 0.16 250);
  --accent:       oklch(58% 0.16 245);

  --success:      oklch(58% 0.15 155);
  --success-soft: oklch(94% 0.05 155);
  --warning:      oklch(72% 0.16 75);
  --warning-soft: oklch(95% 0.07 80);
  --danger:       oklch(58% 0.20 25);
  --danger-soft:  oklch(95% 0.06 25);
  --info:         oklch(60% 0.13 235);
  --info-soft:    oklch(95% 0.04 235);

  --role-coach:           oklch(54% 0.16 195);
  --role-coach-soft:      oklch(94% 0.05 195);
  --role-consultant:      oklch(58% 0.18 30);
  --role-consultant-soft: oklch(95% 0.06 30);
  --role-principal:       oklch(48% 0.18 285);
  --role-principal-soft:  oklch(95% 0.05 285);

  --r-sm: 6px;
  --r:    10px;
  --r-lg: 14px;
  --r-xl: 20px;

  --shadow-sm: 0 1px 2px rgba(15,23,42,0.04);
  --shadow:    0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04);
  --shadow-lg: 0 10px 30px -10px rgba(15,23,42,0.18), 0 4px 12px -4px rgba(15,23,42,0.06);

  --font-sans: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', 'Segoe UI', system-ui, sans-serif;
}
"""

COMMON_JS_APPEND = """
  JR.FETCH_TIMEOUT = 12000;

  JR.fetchJSON = async function(path, token) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), JR.FETCH_TIMEOUT);
    try {
      const sep = path.includes('?') ? '&' : '?';
      const url = path + sep + 'token=' + encodeURIComponent(token);
      const r = await fetch(url, { signal: ctrl.signal });
      clearTimeout(timer);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return await r.json();
    } catch (e) {
      clearTimeout(timer);
      if (e.name === 'AbortError') throw new Error('请求超时，请检查网络');
      throw e;
    }
  };

  JR.reportError = function(context, err) {
    console.error('[JR Error]', context, err);
  };

  JR.pad2 = function(n) { return String(n).padStart(2, '0'); };
  JR.isoDate = function(d) {
    return d.getFullYear() + '-' + JR.pad2(d.getMonth()+1) + '-' + JR.pad2(d.getDate());
  };
  if (!JR.todayISO) JR.todayISO = function() { return JR.isoDate(new Date()); };
  JR.weekdayCN = function(d) { return ['日','一','二','三','四','五','六'][d.getDay()]; };

  JR.toast = function(msg, ok) {
    let el = document.getElementById('jr-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'jr-toast';
      el.style.cssText = 'position:fixed;top:16px;left:50%;transform:translateX(-50%);padding:10px 18px;border-radius:999px;color:#fff;font-size:13px;font-weight:500;z-index:200;opacity:0;transition:opacity .18s;max-width:calc(100vw - 28px);box-shadow:0 10px 30px rgba(15,23,42,.18);';
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.style.background = ok ? 'oklch(58% 0.15 155)' : 'oklch(58% 0.20 25)';
    el.style.opacity = '1';
    clearTimeout(JR._toastTimer);
    JR._toastTimer = setTimeout(() => { el.style.opacity = '0'; }, 2400);
  };
"""

EVENTS_CONTENT = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>赛事中心</title>
<link rel="stylesheet" href="/static/design-tokens.css">
<style>
  body { font-family: var(--font-sans); background: var(--bg); color: var(--fg); padding: 20px; margin: 0; }
  .wrap { max-width: 900px; margin: 0 auto; }
  .page-header { margin-bottom: 20px; }
  .page-header h1 { font-size: 20px; font-weight: 600; margin-bottom: 4px; }
  .page-header p { color: var(--muted); font-size: 13px; }
  .event-tabs { display: flex; gap: 8px; margin-bottom: 16px; }
  .etab { padding: 8px 16px; border: 1px solid var(--border); border-radius: var(--r); background: var(--surface); cursor: pointer; font-size: 13px; }
  .etab.active { background: var(--brand); color: #fff; border-color: var(--brand); }
  .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-lg); padding: 18px; margin-bottom: 12px; }
  .empty { text-align: center; padding: 48px 20px; color: var(--muted); }
</style>
</head>
<body>
<div class="wrap">
  <div class="page-header">
    <h1>赛事中心</h1>
    <p>NYBO · 校区赛事报名 · 成绩追踪</p>
  </div>
  <div class="event-tabs">
    <button class="etab active" data-tab="upcoming">即将开赛</button>
    <button class="etab" data-tab="ongoing">进行中</button>
    <button class="etab" data-tab="past">历史赛事</button>
    <button class="etab" data-tab="signup">报名管理</button>
  </div>
  <div id="eventContent">
    <div class="empty">
      <div style="font-size:32px;margin-bottom:12px">🏆</div>
      <div style="font-weight:500;margin-bottom:6px">赛事模块建设中</div>
      <div style="font-size:13px">功能上线后将在此展示 NYBO 赛程、校区内部赛事报名及成绩记录</div>
    </div>
  </div>
</div>
<script>
  document.querySelectorAll('.etab').forEach(t => {
    t.onclick = () => {
      document.querySelectorAll('.etab').forEach(x => x.classList.remove('active'));
      t.classList.add('active');
    };
  });
</script>
</body>
</html>
"""

ATTENDANCE_SUMMARY_ROUTE = '''

@register_route("GET", "/api/attendance/summary")
def attendance_summary(http, params):
    month = (params.get("month") or [""])[0].strip()
    campus = (params.get("campus") or [""])[0].strip()
    if not month or len(month) != 7:
        http.send_json({"success": False, "error": "month 格式应为 YYYY-MM"}, status=400)
        return
    start = month + "-01"
    y, m = int(month[:4]), int(month[5:7])
    if m == 12:
        end = f"{y + 1}-01-01"
    else:
        end = f"{y}-{m + 1:02d}-01"

    q = """
        SELECT name, campus,
               SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) AS present_days,
               SUM(CASE WHEN status = 'leave' THEN 1 ELSE 0 END) AS leave_days,
               SUM(CASE WHEN status = 'late' THEN 1 ELSE 0 END) AS late_count,
               SUM(CASE WHEN status = 'absent' THEN 1 ELSE 0 END) AS absent_days
        FROM attendance_manual
        WHERE work_date >= ? AND work_date < ?
    """
    args = [start, end]
    if campus:
        q += " AND campus = ?"
        args.append(campus)
    q += " GROUP BY name, campus ORDER BY campus, name"

    with sqlite3.connect(DB, timeout=10) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(q, args).fetchall()
    items = [
        {
            "name": r["name"],
            "campus": r["campus"],
            "present_days": r["present_days"] or 0,
            "leave_days": r["leave_days"] or 0,
            "late_count": r["late_count"] or 0,
            "absent_days": r["absent_days"] or 0,
        }
        for r in rows
    ]
    http.send_json({"success": True, "items": items})
'''


def backup(path: Path):
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + f".bak.cursor_plan_{STAMP}"))


def task5_principal(content: str) -> str:
    content = re.sub(
        r"const PRINCIPAL_BY_CAMPUS=\{[^}]+\};\n?",
        "",
        content,
    )
    old_pop = (
        "function populateNames(){const campus=val('campus');const expected=PRINCIPAL_BY_CAMPUS[campus];"
        "const people=(roster[campus]||[]).filter(p=>p.name===expected || /校区校长/.test(p.position||''));"
        "$('name').innerHTML='<option value=\"\">请选择姓名</option>'+people.map(p=>`<option value=\"${p.name}\">${p.name}（${p.position}）</option>`).join('');"
        "if(expected&&people.some(p=>p.name===expected))$('name').value=expected;updateGoal();updateEarnings();}"
    )
    new_pop = (
        "function populateNames(){const campus=val('campus');"
        "const people=(roster[campus]||[]).filter(p=>/校长/.test(p.position||'')||(p.role||'').toLowerCase()==='principal');"
        "$('name').innerHTML='<option value=\"\">请选择姓名</option>'+people.map(p=>`<option value=\"${p.name}\">${p.name}（${p.position}）</option>`).join('');"
        "if(people.length===1)$('name').value=people[0].name;updateGoal();updateEarnings();}"
    )
    if old_pop in content:
        content = content.replace(old_pop, new_pop)
    else:
        raise RuntimeError("populateNames pattern not found in principal.html")
    return content


def task3_principal(content: str) -> str:
    old_submit = (
        "async function submitData(payload){const r=await fetchWithTimeout(`${API_SERVER}/api/submit`,"
        "{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});"
        "const d=await r.json();if(d.already_submitted&&confirm(`${d.message}\\n是否覆盖更新？`))"
        "return submitData({...payload,force:true});if(!d.success)throw new Error(d.error||d.message||'提交失败');return d;}"
    )
    new_submit = (
        "async function submitData(payload){const r=await fetchWithTimeout(`${API_SERVER}/api/submit`,"
        "{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});"
        "const d=await r.json();if(d.already_submitted&&confirm(`${d.message}\\n是否覆盖更新？`))"
        "return submitData({...payload,force:true});if(!d.success)throw new Error(d.error||d.message||'提交失败');"
        "document.dispatchEvent(new CustomEvent('jr:submitSuccess',{detail:{payload,result:d}}));return d;}"
    )
    if old_submit not in content:
        raise RuntimeError("submitData not found in principal.html")
    content = content.replace(old_submit, new_submit)

  # enhancePrincipalForm wrap removal
    old_wrap1 = (
        "const oldSubmitData=submitData;submitData=async function(payload){const result=await oldSubmitData(payload);"
        "localStorage.removeItem(draftKey);localStorage.setItem(`principal_last_${payload.campus}`,JSON.stringify(payload));"
        "$('successLayer').classList.add('show');setTimeout(()=>$('successLayer').classList.remove('show'),1500);"
        "updateEarnings();return result;};"
    )
    new_wrap1 = (
        "document.addEventListener('jr:submitSuccess',function(e){const payload=e.detail.payload;"
        "localStorage.removeItem(draftKey);localStorage.setItem(`principal_last_${payload.campus}`,JSON.stringify(payload));"
        "$('successLayer').classList.add('show');setTimeout(()=>$('successLayer').classList.remove('show'),1500);"
        "updateEarnings();});"
    )
    if old_wrap1 not in content:
        raise RuntimeError("enhancePrincipalForm submitData wrap not found")
    content = content.replace(old_wrap1, new_wrap1)

    old_wrap2 = (
        "  const oldSubmitTA=submitData;\n"
        "  submitData=async function(payload){\n"
        "    const r=await oldSubmitTA(payload);\n"
        "    try{localStorage.removeItem(draftKey);}catch(e){}\n"
        "    list.innerHTML='';\n"
        "    for(let i=0;i<3;i++) list.appendChild(template({},true));\n"
        "    return r;\n"
        "  };"
    )
    new_wrap2 = (
        "  document.addEventListener('jr:submitSuccess',function(){\n"
        "    try{localStorage.removeItem(draftKey);}catch(e){JR.reportError('tomorrowActionsDraft',e);}\n"
        "    list.innerHTML='';\n"
        "    for(let i=0;i<3;i++) list.appendChild(template({},true));\n"
        "  });"
    )
    if old_wrap2 not in content:
        raise RuntimeError("tomorrowActions submitData wrap not found")
    content = content.replace(old_wrap2, new_wrap2)
    return content


ROLE_OVERRIDES = {
    "principal.html": """  --role-color: oklch(48% 0.18 285);
  --role-soft:  oklch(95% 0.05 285);
""",
    "coach.html": """  --role-color: oklch(54% 0.16 195);
  --role-soft:  oklch(94% 0.05 195);
""",
    "consult.html": """  --role-color: oklch(58% 0.18 30);
  --role-soft:  oklch(95% 0.06 30);
""",
    "entry.html": """  --role-color: oklch(42% 0.14 250);
  --role-soft:  oklch(94% 0.04 250);
""",
}


def task1_html(content: str, fname: str) -> str:
    if '<link rel="stylesheet" href="/static/design-tokens.css">' not in content:
        content = content.replace(
            '<meta charset="UTF-8">',
            '<meta charset="UTF-8">\n    <link rel="stylesheet" href="/static/design-tokens.css">',
            1,
        )
        content = content.replace(
            '<meta charset="UTF-8"/>',
            '<meta charset="UTF-8"/>\n    <link rel="stylesheet" href="/static/design-tokens.css">',
            1,
        )

    override = ROLE_OVERRIDES.get(fname, "")
    pattern = re.compile(
        r":root\s*\{[^}]*--font-sans:[^;]+;\s*\}\s*",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise RuntimeError(f":root block not found in {fname}")
    replacement = ":root {\n" + override + "}\n" if override else ":root {}\n"
    content = pattern.sub(replacement, content, count=1)
    return content


CATCH_CONTEXTS = {
    "loadPersonalGoals": "loadPersonalGoals",
    "loadRoster": "loadRoster",
    "updateEarnings": "updateEarnings",
    "readEntryIdentity": "readEntryIdentity",
    "initReportContext": "initReportContext",
    "restoreDraft": "restoreDraft",
    "loadLastSnapshot": "loadLastSnapshot",
    "doPrefill": "doPrefill",
    "consult_last": "saveConsultLast",
    "tomorrowActionsDraft": "tomorrowActionsDraft",
}


def task4_catches(content: str, page: str) -> str:
    # loadRoster / loadPersonalGoals
    content = re.sub(
        r"async function loadPersonalGoals\(\)\{try\{[^}]+\}catch\(e\)\{\}\}",
        "async function loadPersonalGoals(){try{const r=await fetchWithTimeout(`${API_SERVER}/api/goals?token=${encodeURIComponent(API_TOKEN)}`);if(r.ok)personalGoals=(await r.json()).personal_goals||{};}catch(e){JR.reportError('loadPersonalGoals',e);}}",
        content,
    )
    content = re.sub(
        r"async function loadRoster\(\)\{try\{[^}]+\}catch\(e\)\{\}\}",
        "async function loadRoster(){try{const r=await fetchWithTimeout(`${API_SERVER}/api/roster?token=${encodeURIComponent(API_TOKEN)}`);if(r.ok)roster=await r.json();}catch(e){JR.reportError('loadRoster',e);}}",
        content,
    )
    content = re.sub(
        r"\}catch\(e\)\{card\.style\.display='none';\}\}",
        "}catch(e){JR.reportError('updateEarnings',e);card.style.display='none';}}",
        content,
    )
    content = re.sub(
        r"readEntryIdentity\(\)\{[^}]+catch\(e\)\{\}\}return",
        lambda m: m.group(0).replace("catch(e){}", "catch(e){JR.reportError('readEntryIdentity',e);}") ,
        content,
    )
    content = re.sub(
        r"try\{draft=JSON\.parse\(localStorage\.getItem\(draftKey\)\|\|'\{\}'\);\}catch\(e\)\{\}",
        "try{draft=JSON.parse(localStorage.getItem(draftKey)||'{}');}catch(e){JR.reportError('initReportContext',e);}",
        content,
    )
    content = re.sub(
        r"restoreDraft\(\)\{try\{[^}]+catch\(e\)\{\}\}",
        lambda m: m.group(0).replace("catch(e){}", "catch(e){JR.reportError('restoreDraft',e);}"),
        content,
    )
    content = re.sub(
        r"loadLastSnapshot\(campus\)\{[^}]+catch\(e\)\{return null;\}\}",
        lambda m: m.group(0).replace("catch(e){return null;}", "catch(e){JR.reportError('loadLastSnapshot',e);return null;}"),
        content,
    )
    content = re.sub(
        r"catch\(e\)\{hidePrefillBar\(\);\}\}\)",
        "catch(e){JR.reportError('doPrefill',e);hidePrefillBar();}})",
        content,
    )
    content = re.sub(
        r"try\{localStorage\.setItem\(`consult_last_\$\{payload\.campus\}_\$\{payload\.name\}`[^}]+\}catch\(e\)\{\}",
        lambda m: m.group(0).replace("catch(e){}", "catch(e){JR.reportError('saveConsultLast',e);}"),
        content,
    )
    return content


def add_common_js_script(content: str) -> str:
    if "/static/common.js" in content:
        return content
    return content.replace(
        "<title>",
        '<script src="/static/common.js"></script>\n    <title>',
        1,
    )


def task2_common_js(path: Path):
    text = path.read_text(encoding="utf-8")
    if "JR.reportError" in text:
        return
    text = text.replace(
        "  global.JR = { esc, getToken, apiUrl, apiGet, apiPost, wecomSession, todayISO };",
        "  const JR = { esc, getToken, apiUrl, apiGet, apiPost, wecomSession, todayISO };" + COMMON_JS_APPEND + "\n  global.JR = JR;",
    )
    path.write_text(text, encoding="utf-8")


def task6_attendance(content: str) -> str:
    if 'data-pane="summary"' in content:
        return content
    content = content.replace(
        '<button class="tab" data-pane="manual">手动出勤</button>',
        '<button class="tab" data-pane="manual">手动出勤</button>\n    <button class="tab" data-pane="summary">汇总</button>',
    )
    content = content.replace(
        '  <p style="margin-top:12px"><a href="/entry.html">← 返回日报入口</a></p>',
        """  <div id="pane-summary" class="card hidden">
    <h2 style="font-size:1rem;margin-bottom:8px">月度出勤汇总</h2>
    <div class="row" style="margin-bottom:10px">
      <div>
        <label>月份</label>
        <input type="month" id="sumMonth" />
      </div>
      <div>
        <label>校区（留空=全部）</label>
        <select id="sumCampus">
          <option value="">全部校区</option>
          <option>一中校区</option><option>二中校区</option><option>吴忠校区</option>
          <option>阅海校区</option><option>实验二小校区</option><option>湖畔校区</option>
          <option>十二小校区</option><option>中海环宇校区</option>
        </select>
      </div>
    </div>
    <button class="btn" id="btnLoadSummary" style="margin-bottom:14px">查询</button>
    <div class="list" id="summaryList"></div>
  </div>
  <p style="margin-top:12px"><a href="/entry.html">← 返回日报入口</a></p>""",
    )
    content = content.replace(
        "['leave','approve','manual'].forEach(p=>{",
        "['leave','approve','manual','summary'].forEach(p=>{",
    )
    content = content.replace(
        "      if(t.dataset.pane==='manual') loadManual();",
        "      if(t.dataset.pane==='manual') loadManual();\n      if(t.dataset.pane==='summary') initSummary();",
    )
    summary_js = """
  function initSummary() {
    const today = new Date();
    document.getElementById('sumMonth').value =
      today.getFullYear() + '-' + String(today.getMonth() + 1).padStart(2, '0');
  }

  document.getElementById('btnLoadSummary').onclick = async function() {
    const month = document.getElementById('sumMonth').value;
    const campus = document.getElementById('sumCampus').value;
    const el = document.getElementById('summaryList');
    el.innerHTML = '<div class="item">加载中...</div>';
    try {
      const params = { month };
      if (campus) params.campus = campus;
      const r = await JR.apiGet('/api/attendance/summary', params);
      if (!r.success || !r.items || !r.items.length) {
        el.innerHTML = '<div class="item">暂无数据</div>';
        return;
      }
      el.innerHTML = r.items.map(it => `
        <div class="item">
          <strong>${JR.esc(it.name)}</strong>
          <span class="badge">${JR.esc(it.campus)}</span>
          <div style="margin-top:4px;font-size:.82rem;color:var(--muted)">
            正常 ${it.present_days || 0} 天
            · 请假 ${it.leave_days || 0} 天
            · 迟到 ${it.late_count || 0} 次
            · 缺勤 ${it.absent_days || 0} 天
          </div>
        </div>`).join('');
    } catch(e) {
      JR.reportError('loadAttendanceSummary', e);
      el.innerHTML = '<div class="item" style="color:red">加载失败，请重试</div>';
    }
  };
"""
    content = content.replace("})();\n</script>\n<script src=\"/footer.js\">", summary_js + "})();\n</script>\n<script src=\"/footer.js\">")
    return content


def task7_summary(content: str) -> str:
    return content.replace(
        "{ group: 'manage', key: 'events',     label: '赛事中心',     comingSoon: true,                      desc: 'NYBO / 校区赛事（规划中）' },",
        "{ group: 'manage', key: 'events',     label: '赛事中心',     src: '/events_content.html', desc: 'NYBO / 校区赛事报名 · 成绩追踪' },",
    )


def patch_app_py():
    path = BASE / "app.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    additions = [
        '    "/static/design-tokens.css",',
        '    "/events_content.html",',
    ]
    for line in additions:
        if line.strip().strip('",') not in text:
            text = text.replace('    "/static/common.js",\n}', '    "/static/common.js",\n' + line + '\n}')
    path.write_text(text, encoding="utf-8")


def patch_attendance_py():
    path = BASE / "routes" / "attendance.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    if "/api/attendance/summary" not in text:
        text = text.rstrip() + ATTENDANCE_SUMMARY_ROUTE + "\n"
        path.write_text(text, encoding="utf-8")


def main():
    STATIC.mkdir(parents=True, exist_ok=True)
    dt = STATIC / "design-tokens.css"
    backup(dt)
    dt.write_text(DESIGN_TOKENS, encoding="utf-8")

    for name in ("common.js",):
        for p in (STATIC / name, HTML / name):
            if p.exists():
                backup(p)
                task2_common_js(p)

    principal = HTML / "principal.html"
    backup(principal)
    ptext = principal.read_text(encoding="utf-8")
    ptext = task5_principal(ptext)
    ptext = task3_principal(ptext)
    ptext = add_common_js_script(ptext)
    ptext = task4_catches(ptext, "principal")
    ptext = task1_html(ptext, "principal.html")
    principal.write_text(ptext, encoding="utf-8")

    for fname in ("coach.html", "consult.html", "entry.html"):
        path = HTML / fname
        backup(path)
        text = path.read_text(encoding="utf-8")
        text = add_common_js_script(text)
        text = task4_catches(text, fname.replace(".html", ""))
        text = task1_html(text, fname)
        path.write_text(text, encoding="utf-8")

    attendance = HTML / "attendance.html"
    backup(attendance)
    atext = task6_attendance(attendance.read_text(encoding="utf-8"))
    attendance.write_text(atext, encoding="utf-8")

    events = HTML / "events_content.html"
    backup(events)
    events.write_text(EVENTS_CONTENT, encoding="utf-8")

    summary = HTML / "summary.html"
    backup(summary)
    stext = task7_summary(summary.read_text(encoding="utf-8"))
    summary.write_text(stext, encoding="utf-8")

    patch_attendance_py()
    patch_app_py()
    print("OK: all tasks applied", STAMP)


if __name__ == "__main__":
    main()

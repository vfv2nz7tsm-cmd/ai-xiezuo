"""
/api/quality/resolve  — 手动关闭数据质量问题（备注必填）
/api/quality/reopen   — 将已处理异常重开为 open（备注必填）
/api/quality/list-open — 列出所有非缺报的 open 问题（供配置中心使用）
"""
import json, sqlite3
from datetime import datetime
from route_table import register_route
from routes.salary_blocking import get_salary_blocking_issues, is_salary_blocking_issue

DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
BATCH_RESOLVE_MAX = 500


def _ensure_quality_columns(conn):
    cols = {r[1] for r in conn.execute("PRAGMA table_info(data_quality_issues)").fetchall()}
    if "resolution_note" not in cols:
        conn.execute("ALTER TABLE data_quality_issues ADD COLUMN resolution_note TEXT")
    if "resolved_by" not in cols:
        conn.execute("ALTER TABLE data_quality_issues ADD COLUMN resolved_by TEXT")


def _owner_suggestion(issue):
    issue_type = issue.get("issue_type")
    role = issue.get("role") or ""
    if issue_type == "missing_report":
        if "coach" in role.lower() or role == "教练":
            return "校区教练负责人", "缺报先由校区教练负责人催交日报"
        if "consult" in role.lower() or role == "顾问":
            return "校区顾问负责人", "缺报先由校区顾问负责人催交日报"
        return "校区负责人", "缺报先由校区负责人确认责任人并催交"
    if issue_type in {"official_revenue_missing", "negative_value"}:
        return "校区负责人", "营收和负数异常需要校区负责人先核对原始数据"
    if issue_type == "zero_consume_with_lessons":
        return "教练负责人", "有课无课消需要教练负责人核对上课与课消记录"
    if issue_type == "risk_event":
        return "校区负责人", "风险事件需要校区负责人先给处理口径"
    if issue_type == "principal_zero_revenue":
        return "校区负责人", "核对校长日报官方营收是否漏填；确认非周日误报后补正或备注说明"
    if issue_type == "coach_zero_lessons":
        return "教练负责人", "核对教练日报上课节数是否漏填；确认当日是否实际上课"
    if issue_type == "consult_zero_sales_streak":
        return "校区顾问负责人", "核对连续 3 个营业日新签+续费是否均为 0；区分真实零销售与漏填"
    return "校区负责人", "数据异常默认由校区负责人先确认"


def _nudge_text(issue, owner):
    campus = issue.get("campus") or "未分校区"
    name = issue.get("name") or "相关人员"
    issue_date = issue.get("issue_date") or ""
    issue_type = issue.get("issue_type_label") or issue.get("issue_type") or "异常"
    severity = issue.get("severity_label") or issue.get("severity") or "异常"
    message = issue.get("message") or ""
    salary_tip = "；该问题可能影响薪酬/经营复核" if issue.get("salary_blocking") else ""
    return (
        f"【日报异常催办】{owner}请今天内处理：{issue_date} {campus} {name} "
        f"出现“{issue_type}”（{severity}）：{message}{salary_tip}。"
        "处理后请在异常中心标记已处理并填写备注。"
    )


def _send_wecom_nudge(issue, owner, cfg):
    """发送异常催办企微消息。owner 为责任人标签字符串，或 None 时自动推断。"""
    webhook = cfg.get("wechat_webhook")
    if not webhook:
        return {"success": False, "error": "webhook 未配置"}

    owner_label = owner if isinstance(owner, str) and owner else _owner_suggestion(issue)[0]
    role_labels = {"coach": "教练", "consult": "顾问", "principal": "校长"}
    role_label = issue.get("role_label") or role_labels.get(issue.get("role"), issue.get("role") or "")
    issue_type_label = issue.get("issue_type_label") or issue.get("issue_type") or "异常"
    first_seen = (issue.get("first_seen_at") or issue.get("issue_date") or "")[:10]

    nudge = _nudge_text(issue, owner_label)
    if not nudge:
        return {"success": False, "error": "无催办内容"}

    text = f"""## 异常待处理提醒

**{issue.get('campus') or '未分校区'}** {issue.get('name') or '相关人员'}（{role_label}）

{nudge}

> 问题类型：{issue_type_label}  
> 首次发现：{first_seen}  
> 查看详情：https://jrsport.cn/summary.html#quality
"""

    import urllib.request

    payload = json.dumps(
        {"msgtype": "markdown", "markdown": {"content": text}},
        ensure_ascii=False,
    ).encode("utf-8")

    try:
        req = urllib.request.Request(
            webhook,
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        return {"success": result.get("errcode", 0) == 0, "response": result}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _session_campus_scope(http):
    try:
        session = http.wecom_session() or {}
    except Exception:
        session = {}
    if session.get("platform_console"):
        return None
    campuses = []
    for c in session.get("campuses") or []:
        c = (c or "").strip()
        if c:
            campuses.append(c)
    campus = (session.get("campus") or "").strip()
    if campus:
        campuses.append(campus)
    return list(dict.fromkeys(campuses))


def _count_accessible_issues(conn, column, values, campuses):
    if not values:
        return 0
    placeholders = ",".join("?" * len(values))
    where = [f"{column} IN ({placeholders})"]
    args = list(values)
    if campuses:
        campus_placeholders = ",".join("?" * len(campuses))
        where.append(f"campus IN ({campus_placeholders})")
        args.extend(campuses)
    row = conn.execute(
        f"SELECT COUNT(DISTINCT {column}) AS c FROM data_quality_issues WHERE {' AND '.join(where)}",
        args,
    ).fetchone()
    return int((row or [0])[0] or 0)


def _issues_accessible(http, conn, column, values):
    """与 resolve-batch 相同：总部 platform_console 全量；否则限 session 校区。"""
    issue_values = [str(v).strip() for v in (values or []) if str(v).strip()]
    issue_values = list(dict.fromkeys(issue_values))
    if not issue_values:
        return False
    campuses = _session_campus_scope(http)
    return _count_accessible_issues(conn, column, issue_values, campuses) == len(issue_values)


@register_route("POST", "/api/quality/resolve", required_role="platform_console")
def resolve_issue(http, body):
    issue_key = (body or {}).get("issue_key")
    note = (
        (body or {}).get("note")
        or (body or {}).get("resolution_note")
        or ""
    ).strip()
    actor = ((body or {}).get("actor") or (body or {}).get("resolved_by") or "").strip()
    if not issue_key:
        http.send_json({"success": False, "error": "issue_key required"}, status=400)
        return
    if not note:
        http.send_json({"success": False, "error": "处理备注不能为空"}, status=400)
        return
    conn = sqlite3.connect(DB, timeout=10)
    _ensure_quality_columns(conn)
    if not _issues_accessible(http, conn, "issue_key", [issue_key]):
        conn.close()
        http.send_json({"error": "包含无权限记录"}, status=403)
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        """
        UPDATE data_quality_issues
        SET status='resolved', resolved_at=?, last_seen_at=?,
            resolution_note=?, resolved_by=?
        WHERE issue_key=? AND status!='resolved'
        """,
        (now, now, note, actor, issue_key)
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        http.send_json({"success": False, "error": "issue not found or already resolved"})
    else:
        http.send_json({"success": True, "resolved": issue_key})


@register_route("POST", "/api/quality/reopen", required_role="platform_console")
def reopen_issue(http, body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    issue_key = (body or {}).get("issue_key")
    note = (
        (body or {}).get("note")
        or (body or {}).get("reopen_note")
        or ""
    ).strip()
    actor = ((body or {}).get("actor") or (body or {}).get("reopened_by") or "").strip()
    if not issue_key:
        http.send_json({"success": False, "error": "issue_key required"}, status=400)
        return
    if not note:
        http.send_json({"success": False, "error": "重开备注不能为空"}, status=400)
        return
    conn = sqlite3.connect(DB, timeout=10)
    _ensure_quality_columns(conn)
    row = conn.execute(
        "SELECT status, resolution_note FROM data_quality_issues WHERE issue_key=?",
        (issue_key,),
    ).fetchone()
    if not row:
        conn.close()
        http.send_json({"success": False, "error": "issue not found"}, status=404)
        return
    if (row[0] or "") != "resolved":
        conn.close()
        http.send_json({"success": False, "error": "仅已处理异常可重开"}, status=409)
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    prev_note = (row[1] or "").strip()
    reopen_line = f"[重开 {now} {actor or '总部'}] {note}"
    new_note = f"{prev_note}\n{reopen_line}".strip() if prev_note else reopen_line
    cur = conn.execute(
        """
        UPDATE data_quality_issues
        SET status='open', resolved_at=NULL, resolved_by=NULL, last_seen_at=?,
            resolution_note=?
        WHERE issue_key=? AND status='resolved'
        """,
        (now, new_note, issue_key),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        http.send_json({"success": False, "error": "重开失败"}, status=409)
    else:
        http.send_json({"success": True, "reopened": issue_key, "status": "open"})


@register_route("POST", "/api/quality/resolve-batch", required_role="platform_console")
def resolve_issues_batch(http, body):
    if not http.role_ok("platform_console"):
        http.send_forbidden("platform_console")
        return
    payload = body or {}
    note = payload.get("note", "")
    if not str(note).strip():
        http.send_json({"error": "处理备注不能为空"}, status=400)
        return
    issue_ids = payload.get("ids", [])
    if issue_ids is None:
        issue_ids = []
    if not isinstance(issue_ids, list):
        issue_ids = [issue_ids]
    if len(issue_ids) > BATCH_RESOLVE_MAX:
        http.send_json({"error": f"单次最多{BATCH_RESOLVE_MAX}条"}, status=400)
        return
    issue_keys = payload.get("issue_keys") or []
    if not isinstance(issue_keys, list):
        issue_keys = [issue_keys]
    if len(issue_keys) > BATCH_RESOLVE_MAX:
        http.send_json({"error": f"单次最多{BATCH_RESOLVE_MAX}条"}, status=400)
        return
    actor = str(payload.get("actor") or payload.get("resolved_by") or "").strip()
    ids_mode = bool(issue_ids)
    issue_values = [str(k).strip() for k in (issue_ids if ids_mode else issue_keys) if str(k).strip()]
    issue_values = list(dict.fromkeys(issue_values))
    if not issue_values:
        http.send_json({"success": False, "error": "issue_keys required"}, status=400)
        return
    column = "id" if ids_mode else "issue_key"
    placeholders = ",".join("?" * len(issue_values))
    conn = sqlite3.connect(DB, timeout=10)
    _ensure_quality_columns(conn)
    if not _issues_accessible(http, conn, column, issue_values):
        conn.close()
        http.send_json({"error": "包含无权限记录"}, status=403)
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        f"""
        UPDATE data_quality_issues
        SET status='resolved', resolved_at=?, last_seen_at=?,
            resolution_note=?, resolved_by=?
        WHERE status!='resolved' AND {column} IN ({placeholders})
        """,
        (now, now, str(note).strip(), actor, *issue_values),
    )
    conn.commit()
    conn.close()
    http.send_json({"success": True, "requested": len(issue_values), "resolved": cur.rowcount})

@register_route("GET", "/api/quality/list-open")
def list_open_issues(http, params):
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT issue_key, issue_date, issue_type, severity, campus, name, message "
        "FROM data_quality_issues WHERE status='open' AND issue_type!='missing_report' "
        "ORDER BY severity DESC, issue_date DESC LIMIT 200"
    ).fetchall()
    conn.close()
    http.send_json({"success": True, "issues": [dict(r) for r in rows]})


@register_route("GET", "/api/quality/progress")
def quality_progress(http, params):
    month = (params.get("month") or [""])[0].strip()
    salary_blocking_only = (params.get("salary_blocking") or [""])[0].strip() in {"1", "true", "yes"}
    if not month:
        month = datetime.now().strftime("%Y-%m")
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        http.send_json({"success": False, "error": "month 格式应为 YYYY-MM"}, status=400)
        return

    where = ["issue_date LIKE ?"]
    args = [month + "-%"]
    if salary_blocking_only:
        where.append("status='open'")
        where.append("severity IN ('high','medium')")
    where_sql = " AND ".join(where)

    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        f"""
        SELECT issue_type, severity, campus, role, status
        FROM data_quality_issues
        WHERE {where_sql}
        """,
        args,
    ).fetchall()
    conn.close()

    campuses = {}
    owners = {}
    for r in rows:
        item = dict(r)
        campus = item.get("campus") or "未分校区"
        owner, _reason = _owner_suggestion(item)
        c = campuses.setdefault(campus, {"campus": campus, "total": 0, "open": 0, "resolved": 0, "high_open": 0})
        o = owners.setdefault(owner, {"owner": owner, "total": 0, "open": 0, "resolved": 0, "high_open": 0})
        for bucket in (c, o):
            bucket["total"] += 1
            if item.get("status") == "resolved":
                bucket["resolved"] += 1
            else:
                bucket["open"] += 1
                if item.get("severity") == "high":
                    bucket["high_open"] += 1

    def sort_key(x):
        return (-x["open"], -x["high_open"], x.get("campus") or x.get("owner") or "")

    http.send_json({
        "success": True,
        "month": month,
        "salary_blocking": salary_blocking_only,
        "total": len(rows),
        "open": sum(1 for r in rows if r["status"] != "resolved"),
        "resolved": sum(1 for r in rows if r["status"] == "resolved"),
        "by_campus": sorted(campuses.values(), key=sort_key),
        "by_owner": sorted(owners.values(), key=sort_key),
    })


@register_route("GET", "/api/quality/center")
def quality_center(http, params):
    """P0 异常中心：包含缺报在内的 open 问题列表与聚合统计。"""
    date = (params.get("date") or [""])[0].strip()
    month = (params.get("month") or [""])[0].strip()
    salary_blocking_only = (params.get("salary_blocking") or [""])[0].strip() in {"1", "true", "yes"}
    status = (params.get("status") or ["open"])[0].strip() or "open"
    campus = (params.get("campus") or [""])[0].strip()
    owner = (params.get("owner") or [""])[0].strip()
    issue_type = (params.get("issue_type") or [""])[0].strip()
    severity = (params.get("severity") or [""])[0].strip()
    try:
        limit = min(max(int((params.get("limit") or ["300"])[0] or 300), 1), 500)
    except (TypeError, ValueError):
        limit = 300
    if month:
        try:
            datetime.strptime(month + "-01", "%Y-%m-%d")
        except ValueError:
            month = ""
    if not date and not month:
        date = datetime.now().strftime("%Y-%m-%d")

    if month:
        where = ["issue_date LIKE ?"]
        args = [month + "-%"]
    else:
        where = ["issue_date=?"]
        args = [date]
    if status != "all":
        where.append("status=?")
        args.append(status)
    if campus:
        where.append("campus=?")
        args.append(campus)
    if issue_type:
        where.append("issue_type=?")
        args.append(issue_type)
    if severity:
        where.append("severity=?")
        args.append(severity)
    if salary_blocking_only:
        blocking_month = month or (date[:7] if date else datetime.now().strftime("%Y-%m"))
        blocking_issues = get_salary_blocking_issues(blocking_month, campus)
        blocking_keys = [
            issue.get("issue_key")
            for issue in blocking_issues
            if issue.get("issue_key") and (month or not date or issue.get("issue_date") == date)
        ]
        if blocking_keys:
            key_placeholders = ",".join("?" * len(blocking_keys))
            where.append(f"issue_key IN ({key_placeholders})")
            args.extend(blocking_keys)
        else:
            where.append("1=0")
    if owner == "校区教练负责人":
        where.append("issue_type='missing_report'")
        where.append("(LOWER(COALESCE(role,'')) LIKE '%coach%' OR role='教练')")
    elif owner == "校区顾问负责人":
        where.append("issue_type='missing_report'")
        where.append("(LOWER(COALESCE(role,'')) LIKE '%consult%' OR role='顾问')")
    elif owner == "教练负责人":
        where.append("issue_type='zero_consume_with_lessons'")
    elif owner == "校区负责人":
        where.append("NOT (issue_type='missing_report' AND (LOWER(COALESCE(role,'')) LIKE '%coach%' OR role='教练' OR LOWER(COALESCE(role,'')) LIKE '%consult%' OR role='顾问'))")
        where.append("issue_type!='zero_consume_with_lessons'")

    where_sql = " AND ".join(where)
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    _ensure_quality_columns(conn)

    rows = conn.execute(
        f"""
        SELECT issue_key, issue_date, issue_type, severity, campus, name, role,
               message, status, first_seen_at, last_seen_at, resolved_at,
               resolution_note, resolved_by
        FROM data_quality_issues
        WHERE {where_sql}
        ORDER BY
          CASE severity WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,
          CASE issue_type WHEN 'missing_report' THEN 0 ELSE 1 END,
          campus, role, name
        LIMIT ?
        """,
        (*args, limit),
    ).fetchall()

    grouped = conn.execute(
        f"""
        SELECT issue_type, severity, COUNT(*) AS count
        FROM data_quality_issues
        WHERE {where_sql}
        GROUP BY issue_type, severity
        ORDER BY count DESC
        """,
        args,
    ).fetchall()

    by_campus = conn.execute(
        f"""
        SELECT COALESCE(campus, '未分校区') AS campus, COUNT(*) AS count,
               SUM(CASE WHEN severity='high' THEN 1 ELSE 0 END) AS high_count
        FROM data_quality_issues
        WHERE {where_sql}
        GROUP BY COALESCE(campus, '未分校区')
        ORDER BY high_count DESC, count DESC, campus
        """,
        args,
    ).fetchall()

    summary = conn.execute(
        f"""
        SELECT COUNT(*) AS total,
               SUM(CASE WHEN severity='high' THEN 1 ELSE 0 END) AS high_count,
               SUM(CASE WHEN severity='medium' THEN 1 ELSE 0 END) AS medium_count,
               SUM(CASE WHEN issue_type='missing_report' THEN 1 ELSE 0 END) AS missing_count,
               SUM(CASE WHEN issue_type!='missing_report' THEN 1 ELSE 0 END) AS data_issue_count
        FROM data_quality_issues
        WHERE {where_sql}
        """,
        args,
    ).fetchone()
    conn.close()

    issue_type_labels = {
        "missing_report": "缺报",
        "official_revenue_missing": "官方营收缺失",
        "zero_consume_with_lessons": "有课无课消",
        "negative_value": "负数异常",
        "risk_event": "风险事件",
        "principal_zero_revenue": "校长官方营收为零",
        "coach_zero_lessons": "教练上课节数为零",
        "coach_missing_lesson_sessions": "教练缺少课节明细",
        "coach_lesson_sessions_mismatch": "课节明细与上课节数不一致",
        "coach_no_consume_target": "教练未配消课目标",
        "coach_hours_lessons_mismatch": "上课节数与消耗课时不一致",
        "consult_zero_sales_streak": "顾问连续零销售",
    }
    severity_labels = {"high": "高危", "medium": "中等", "low": "提醒"}

    issues = []
    for row in rows:
        item = dict(row)
        item["issue_type_label"] = issue_type_labels.get(item["issue_type"], item["issue_type"])
        item["severity_label"] = severity_labels.get(item["severity"], item["severity"])
        item["salary_blocking"] = salary_blocking_only or is_salary_blocking_issue(item)
        owner, owner_reason = _owner_suggestion(item)
        item["suggested_owner"] = owner
        item["owner_reason"] = owner_reason
        item["nudge_text"] = _nudge_text(item, owner)
        issues.append(item)

    http.send_json({
        "success": True,
        "date": date,
        "month": month,
        "period": month or date,
        "salary_blocking": salary_blocking_only,
        "owner": owner,
        "status": status,
        "summary": dict(summary or {}),
        "groups": [dict(r) for r in grouped],
        "by_campus": [dict(r) for r in by_campus],
        "issues": issues,
        "limit": limit,
    })

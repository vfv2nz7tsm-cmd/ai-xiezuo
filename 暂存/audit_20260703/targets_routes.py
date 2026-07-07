"""
校区月度目标（jingrui.db）与日报实际达成对比。
仅对外暴露：营收、消课。DB 列 renewal 存消课目标（万元）；new_students 列保留不读写。
"""
import calendar
import sqlite3
from datetime import datetime

from route_table import register_route
from routes.target_governance import enforce_target_write_allowed, record_target_change
from tools.db_tenant import tid as tenant_tid
from tools.tenant_context import ensure_jingrui_tenant_schema

JINGRUI_DB = "/opt/jingrui-daily-v2/jingrui.db"
WAN_YUAN = 10000.0


def normalize_campus_name(campus, aliases=None):
    campus = (campus or "").strip()
    return (aliases or {}).get(campus, campus)


def _connect_targets():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _init_targets_table():
    with _connect_targets() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campus_targets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              month TEXT NOT NULL,
              campus TEXT NOT NULL,
              new_students INTEGER DEFAULT 0,
              revenue REAL DEFAULT 0,
              renewal REAL DEFAULT 0,
              updated_at TEXT DEFAULT (datetime('now','localtime')),
              UNIQUE(month, campus)
            )
        """)
        conn.commit()


_init_targets_table()
try:
    ensure_jingrui_tenant_schema(JINGRUI_DB)
except Exception:
    pass


def _tid(http=None):
    return tenant_tid(http=http)


def _valid_month(month):
    month = (month or "").strip()
    if len(month) != 7 or month[4] != "-":
        return None
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        return None
    return month


def _clean_correction_note_body(body):
    data = dict(body or {})
    correction_note = data.get("correction_note")
    if not correction_note or not str(correction_note).strip():
        data["correction_note"] = ""
    else:
        data["correction_note"] = str(correction_note).strip()
    return data


def _month_range(month):
    y, m = map(int, month.split("-"))
    last = calendar.monthrange(y, m)[1]
    return f"{month}-01", f"{month}-{last:02d}"


def _campus_list(http):
    cfg = http.store.get_campuses_config()
    return [
        c["name"]
        for c in (cfg.get("campuses") or [])
        if (c.get("status") or "active") == "active"
    ]


def _load_targets(month, http=None):
    tid = _tid(http)
    with _connect_targets() as conn:
        rows = conn.execute(
            """
            SELECT campus, revenue, renewal
            FROM campus_targets WHERE month=? AND tenant_id=? ORDER BY campus
            """,
            (month, tid),
        ).fetchall()
    return {r["campus"]: dict(r) for r in rows}


def _consume_target_wan(row):
    """消课目标存 renewal 列（万元）。"""
    return float((row or {}).get("renewal") or 0)


def _pct(actual, target_wan):
    tgt = float(target_wan or 0) * WAN_YUAN
    act = float(actual or 0)
    if tgt <= 0:
        return 100 if act > 0 else 0
    return int(round(act / tgt * 100))


def _aggregate_actual(http, month):
    """营收=校长 revenue；消课=教练 consume_amt（与日报汇总一致）。"""
    start, end = _month_range(month)
    aliases = http.store.cfg.get("campus_aliases", {})
    metrics = {}

    def bucket(campus):
        if campus not in metrics:
            metrics[campus] = {"revenue": 0.0, "consume": 0.0}
        return metrics[campus]

    for date in http.store.date_range(start, end):
        for r in http.store.list_reports(date):
            campus = normalize_campus_name(r.get("campus"), aliases) or "未分配"
            m = bucket(campus)
            rtype = r.get("type")
            if rtype == "principal":
                m["revenue"] += float(r.get("revenue") or 0)
            elif rtype == "coach":
                m["consume"] += float(r.get("consume_amt") or 0)

    return metrics


@register_route("GET", "/api/targets")
def get_targets(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    stored = _load_targets(month, http=http)
    items = []
    for campus in _campus_list(http):
        row = stored.get(campus) or {}
        items.append({
            "campus": campus,
            "revenue": float(row.get("revenue") or 0),
            "consume": _consume_target_wan(row),
        })
    http.send_json({"success": True, "month": month, "items": items})


@register_route("POST", "/api/targets", required_role="platform_console")
def post_targets(http, body):
    body = _clean_correction_note_body(body)
    month = _valid_month((body or {}).get("month"))
    campus = ((body or {}).get("campus") or "").strip()
    if not month or not campus:
        http.send_json({"success": False, "error": "month 与 campus 必填"}, status=400)
        return
    revenue = float((body or {}).get("revenue") or 0)
    consume = float((body or {}).get("consume") or 0)
    ok, _lock, correction_note = enforce_target_write_allowed(http, month, body)
    if not ok:
        return
    with _connect_targets() as conn:
        before_row = conn.execute(
            "SELECT campus, revenue, renewal FROM campus_targets WHERE month=? AND campus=? AND tenant_id=?",
            (month, campus, _tid(http)),
        ).fetchone()
        before = {
            "campus": before_row["campus"],
            "revenue": float(before_row["revenue"] or 0),
            "consume": float(before_row["renewal"] or 0),
        } if before_row else {}
        after = {"campus": campus, "revenue": revenue, "consume": consume}
        conn.execute(
            """
            INSERT INTO campus_targets (month, campus, new_students, revenue, renewal, updated_at, tenant_id)
            VALUES (?,?,0,?,?, datetime('now','localtime'),?)
            ON CONFLICT(month, campus) DO UPDATE SET
              revenue=excluded.revenue,
              renewal=excluded.renewal,
              updated_at=excluded.updated_at
            """,
            (month, campus, revenue, consume, _tid(http)),
        )
        record_target_change(
            conn, month, "campus", "update" if before else "create",
            campus=campus, before=before, after=after,
            correction_note=correction_note, http=http,
        )
        conn.commit()
    http.send_json({"success": True, "month": month, "campus": campus})


@register_route("GET", "/api/targets/achievement")
def get_achievement(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or datetime.now().strftime("%Y-%m")
    stored = _load_targets(month, http=http)
    actuals = _aggregate_actual(http, month)
    result = []
    campuses = sorted(set(_campus_list(http)) | set(stored.keys()) | set(actuals.keys()))
    for campus in campuses:
        if campus == "未分配":
            continue
        row = stored.get(campus) or {}
        act = actuals.get(campus) or {"revenue": 0.0, "consume": 0.0}
        target = {
            "revenue": float(row.get("revenue") or 0),
            "consume": _consume_target_wan(row),
        }
        actual = {
            "revenue": round(float(act["revenue"]), 2),
            "consume": round(float(act["consume"]), 2),
        }
        result.append({
            "campus": campus,
            "target": target,
            "actual": actual,
            "rate": {
                "revenue": _pct(actual["revenue"], target["revenue"]),
                "consume": _pct(actual["consume"], target["consume"]),
            },
        })
    http.send_json({"success": True, "month": month, "items": result})
"""Target xlsx template export and bulk import."""
import cgi
import sqlite3
from datetime import datetime
from io import BytesIO
from urllib.parse import quote

from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from route_table import register_route
from routes.target_governance import get_month_lock, record_target_change
from routes.targets import JINGRUI_DB, WAN_YUAN, _campus_list, _valid_month, normalize_campus_name

XLSX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
CAMPUS_SHEET = "校区目标"
PERSONAL_SHEET = "个人目标"
CAMPUS_HEADERS = ["校区", "月份（YYYY-MM）", "销售目标（元）", "消课目标（课时）"]
PERSONAL_HEADERS = ["姓名", "工号", "校区", "月份（YYYY-MM）", "个人销售目标（元）", "个人消课目标（课时）"]
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


def _connect():
    conn = sqlite3.connect(JINGRUI_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _now_month():
    return datetime.now().strftime("%Y-%m")


def _campus_comment(campuses):
    campus_text = "、".join(campuses) if campuses else "请先在系统配置校区"
    return (
        "月份格式：2026-06\n"
        f"校区必须与系统一致：{campus_text}\n"
        "数值只填数字，不带单位\n"
        "销售目标按元填写，导入时会换算为系统内部万元口径"
    )


def _style_sheet(ws, headers, campuses):
    ws.freeze_panes = "A2"
    fill = PatternFill("solid", fgColor="EAF2FF")
    comment = Comment(_campus_comment(campuses), "Jingrui")
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = Font(bold=True)
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.comment = Comment(comment.text, comment.author)
        ws.column_dimensions[get_column_letter(col_idx)].width = max(14, min(26, len(header) * 2))
    if campuses:
        joined = ",".join(campuses)
        if len(joined) <= 255:
            dv = DataValidation(type="list", formula1=f'"{joined}"', allow_blank=False)
            ws.add_data_validation(dv)
            campus_col = "A" if ws.title == CAMPUS_SHEET else "C"
            dv.add(f"{campus_col}2:{campus_col}500")


def _staff_no(person):
    for key in ("staff_no", "employee_id", "work_no", "job_no", "id", "工号"):
        value = (person or {}).get(key)
        if value not in (None, ""):
            return str(value)
    return ""


def _active_roster_rows(http, month):
    rows = []
    roster = http.store.get_roster_config(include_inactive=False)
    for campus, people in sorted((roster or {}).items()):
        campus = (campus or "").strip()
        for person in people or []:
            name = (person.get("name") or "").strip()
            if not name:
                continue
            rows.append([name, _staff_no(person), campus, month, "", ""])
    return rows


@register_route("GET", "/api/targets/export-template", required_role="platform_console")
def export_targets_template(http, params):
    month = _valid_month((params.get("month") or [""])[0]) or _now_month()
    campuses = _campus_list(http)

    wb = Workbook()
    ws_campus = wb.active
    ws_campus.title = CAMPUS_SHEET
    ws_personal = wb.create_sheet(PERSONAL_SHEET)

    ws_campus.append(CAMPUS_HEADERS)
    for campus in campuses:
        ws_campus.append([campus, month, "", ""])
    _style_sheet(ws_campus, CAMPUS_HEADERS, campuses)

    ws_personal.append(PERSONAL_HEADERS)
    for row in _active_roster_rows(http, month):
        ws_personal.append(row)
    _style_sheet(ws_personal, PERSONAL_HEADERS, campuses)

    bio = BytesIO()
    wb.save(bio)
    data = bio.getvalue()
    filename = f"jingrui-target-template-{month}.xlsx"
    http.send_response(200)
    http.send_header("Content-Type", XLSX_CONTENT_TYPE)
    http.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(filename)}")
    http.send_header("Content-Length", str(len(data)))
    http.end_headers()
    http.wfile.write(data)


def _text(value):
    if value is None:
        return ""
    return str(value).strip()


def _clean_month(value):
    if isinstance(value, datetime):
        return value.strftime("%Y-%m")
    text = _text(value)
    if len(text) >= 7:
        text = text[:7]
    return _valid_month(text)


def _number(value, field_name):
    if value in (None, ""):
        return 0.0, None
    if isinstance(value, bool):
        return None, f"{field_name}必须是数字"
    if isinstance(value, (int, float)):
        num = float(value)
    else:
        raw = _text(value).replace(",", "")
        try:
            num = float(raw)
        except ValueError:
            return None, f"{field_name}必须是数字"
    if num < 0:
        return None, f"{field_name}不能为负数"
    return num, None


def _is_empty_row(values):
    return all(_text(v) == "" for v in values)


def _campus_lookup(http):
    campuses = _campus_list(http)
    aliases = http.store.cfg.get("campus_aliases", {}) or {}
    lookup = {c: c for c in campuses}
    for alias, official in aliases.items():
        if official in lookup:
            lookup[alias] = official
    return campuses, lookup


def _parse_upload(http):
    length = int(http.headers.get("Content-Length", 0) or 0)
    if length <= 0:
        return None, "上传文件不能为空"
    if length > MAX_UPLOAD_BYTES:
        return None, "上传文件不能超过10MB"
    content_type = http.headers.get("Content-Type", "")
    if not content_type.startswith("multipart/form-data"):
        return None, "请使用 multipart/form-data 上传 xlsx 文件"
    form = cgi.FieldStorage(
        fp=http.rfile,
        headers=http.headers,
        environ={
            "REQUEST_METHOD": "POST",
            "CONTENT_TYPE": content_type,
            "CONTENT_LENGTH": str(length),
        },
    )
    field = None
    for key in ("file", "xlsx", "upload"):
        if key in form:
            field = form[key]
            break
    if isinstance(field, list):
        field = field[0] if field else None
    if field is None or not getattr(field, "file", None):
        return None, "请上传字段名为 file 的 xlsx 文件"
    filename = (getattr(field, "filename", "") or "").lower()
    if filename and not filename.endswith(".xlsx"):
        return None, "只支持 .xlsx 文件"
    data = field.file.read()
    if not data:
        return None, "上传文件不能为空"
    return data, ""


def _before_campus(conn, month, campus):
    row = conn.execute(
        "SELECT campus, revenue, renewal FROM campus_targets WHERE month=? AND campus=?",
        (month, campus),
    ).fetchone()
    if not row:
        return {}
    return {"campus": row["campus"], "revenue": float(row["revenue"] or 0), "consume": float(row["renewal"] or 0)}


def _before_personal(conn, month, campus, name):
    row = conn.execute(
        "SELECT campus, name, revenue, consume FROM personal_targets WHERE month=? AND campus=? AND name=?",
        (month, campus, name),
    ).fetchone()
    if not row:
        return {}
    return {
        "campus": row["campus"],
        "name": row["name"],
        "revenue": float(row["revenue"] or 0),
        "consume": float(row["consume"] or 0),
    }


def _upsert_campus(conn, http, month, campus, revenue_yuan, consume):
    revenue_wan = revenue_yuan / WAN_YUAN
    before = _before_campus(conn, month, campus)
    after = {"campus": campus, "revenue": revenue_wan, "consume": consume}
    record_target_change(
        conn, month, "campus", "bulk_import",
        campus=campus, before=before, after=after, http=http,
    )
    conn.execute(
        """
        INSERT INTO campus_targets (month, campus, new_students, revenue, renewal, updated_at)
        VALUES (?,?,0,?,?, datetime('now','localtime'))
        ON CONFLICT(month, campus) DO UPDATE SET
          revenue=excluded.revenue,
          renewal=excluded.renewal,
          updated_at=excluded.updated_at
        """,
        (month, campus, revenue_wan, consume),
    )


def _upsert_personal(conn, http, month, campus, name, revenue_yuan, consume):
    revenue_wan = revenue_yuan / WAN_YUAN
    before = _before_personal(conn, month, campus, name)
    after = {"campus": campus, "name": name, "revenue": revenue_wan, "consume": consume}
    record_target_change(
        conn, month, "personal", "bulk_import",
        campus=campus, name=name, before=before, after=after, http=http,
    )
    conn.execute(
        """
        INSERT INTO personal_targets (month, campus, name, revenue, consume, updated_at)
        VALUES (?,?,?,?,?, datetime('now','localtime'))
        ON CONFLICT(month, campus, name) DO UPDATE SET
          revenue=excluded.revenue,
          consume=excluded.consume,
          updated_at=excluded.updated_at
        """,
        (month, campus, name, revenue_wan, consume),
    )


def _locked_cache():
    cache = {}

    def locked(month):
        if month not in cache:
            cache[month] = bool(get_month_lock(month).get("locked"))
        return cache[month]

    return locked


def _error(errors, sheet, row, reason):
    errors.append({"sheet": sheet, "row": row, "reason": reason})


def _skip(skipped, sheet, row, reason):
    skipped.append({"sheet": sheet, "row": row, "reason": reason})


def _import_campus_sheet(ws, conn, http, campus_lookup, is_locked, errors, skipped):
    imported = 0
    for row_idx in range(2, ws.max_row + 1):
        values = [ws.cell(row=row_idx, column=i).value for i in range(1, 5)]
        if _is_empty_row(values):
            continue
        campus_raw, month_raw, revenue_raw, consume_raw = values
        campus = normalize_campus_name(_text(campus_raw), campus_lookup)
        month = _clean_month(month_raw)
        if not month:
            _error(errors, CAMPUS_SHEET, row_idx, "月份格式错误，应为 2026-06")
            continue
        if campus not in campus_lookup.values():
            _error(errors, CAMPUS_SHEET, row_idx, f"校区不存在：{_text(campus_raw)}")
            continue
        if is_locked(month):
            _skip(skipped, CAMPUS_SHEET, row_idx, f"目标月份已锁定：{month}")
            continue
        revenue, reason = _number(revenue_raw, "销售目标")
        if reason:
            _error(errors, CAMPUS_SHEET, row_idx, reason)
            continue
        consume, reason = _number(consume_raw, "消课目标")
        if reason:
            _error(errors, CAMPUS_SHEET, row_idx, reason)
            continue
        _upsert_campus(conn, http, month, campus, revenue, consume)
        imported += 1
    return imported


def _import_personal_sheet(ws, conn, http, campus_lookup, is_locked, errors, skipped):
    imported = 0
    for row_idx in range(2, ws.max_row + 1):
        values = [ws.cell(row=row_idx, column=i).value for i in range(1, 7)]
        if _is_empty_row(values):
            continue
        name_raw, _staff_no_raw, campus_raw, month_raw, revenue_raw, consume_raw = values
        name = _text(name_raw)
        campus = normalize_campus_name(_text(campus_raw), campus_lookup)
        month = _clean_month(month_raw)
        if not name:
            _error(errors, PERSONAL_SHEET, row_idx, "姓名不能为空")
            continue
        if not month:
            _error(errors, PERSONAL_SHEET, row_idx, "月份格式错误，应为 2026-06")
            continue
        if campus not in campus_lookup.values():
            _error(errors, PERSONAL_SHEET, row_idx, f"校区不存在：{_text(campus_raw)}")
            continue
        if is_locked(month):
            _skip(skipped, PERSONAL_SHEET, row_idx, f"目标月份已锁定：{month}")
            continue
        revenue, reason = _number(revenue_raw, "个人销售目标")
        if reason:
            _error(errors, PERSONAL_SHEET, row_idx, reason)
            continue
        consume, reason = _number(consume_raw, "个人消课目标")
        if reason:
            _error(errors, PERSONAL_SHEET, row_idx, reason)
            continue
        _upsert_personal(conn, http, month, campus, name, revenue, consume)
        imported += 1
    return imported


@register_route("POST", "/api/targets/import", required_role="platform_console", raw_body=True)
def import_targets_xlsx(http, _body):
    data, err = _parse_upload(http)
    if err:
        http.send_json({"success": False, "error": err, "imported": 0, "skipped": 0, "errors": []}, status=400)
        return
    try:
        wb = load_workbook(BytesIO(data), data_only=True)
    except Exception as exc:
        http.send_json({"success": False, "error": f"xlsx 解析失败：{exc}", "imported": 0, "skipped": 0, "errors": []}, status=400)
        return

    _campuses, lookup = _campus_lookup(http)
    errors = []
    skipped_items = []
    imported = 0
    is_locked = _locked_cache()

    with _connect() as conn:
        if CAMPUS_SHEET in wb.sheetnames:
            imported += _import_campus_sheet(wb[CAMPUS_SHEET], conn, http, lookup, is_locked, errors, skipped_items)
        else:
            _error(errors, CAMPUS_SHEET, 1, "缺少 Sheet：校区目标")
        if PERSONAL_SHEET in wb.sheetnames:
            imported += _import_personal_sheet(wb[PERSONAL_SHEET], conn, http, lookup, is_locked, errors, skipped_items)
        else:
            _error(errors, PERSONAL_SHEET, 1, "缺少 Sheet：个人目标")
        conn.commit()

    http.send_json({
        "success": True,
        "imported": imported,
        "skipped": len(skipped_items),
        "skipped_items": skipped_items,
        "errors": errors,
    })

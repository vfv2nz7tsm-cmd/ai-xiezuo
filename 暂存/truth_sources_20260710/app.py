#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


from quality_field_rules import evaluate_field_quality_rules
from utils.report_deadline import should_flag_missing_report
from utils.report_rest import is_rest_report

NUMERIC_FIELDS = {
    "revenue", "consume", "new_cards", "present", "leave", "absent",
    "complaint", "safety", "consume_num", "consume_amt", "consume_hours",
    "lessons", "new_sign", "renew_revenue", "visit_count", "trial_convert",
    "referral", "leads", "refund_amount", "refund_count", "new_num",
    "new_amt", "renew_num", "renew_amt", "follow_num", "call_num",
    "transfer_count", "staff_present", "staff_leave", "staff_absent",
    "personal_new_amt", "personal_new_num", "personal_renew_amt",
    "trial", "trial_count", "new_leads",
}

MONEY_FIELDS = {
    "revenue", "consume", "consume_amt", "new_sign", "renew_revenue",
    "refund_amount", "new_amt", "renew_amt", "personal_new_amt",
    "personal_renew_amt",
}
COUNT_FIELDS = NUMERIC_FIELDS - MONEY_FIELDS
NUMERIC_FIELD_LIMITS = {field: 1_000_000 for field in MONEY_FIELDS}
NUMERIC_FIELD_LIMITS.update({field: 10_000 for field in COUNT_FIELDS})
REPORT_DATE_MIN = datetime(2020, 1, 1).date()
APPROVED_REPORT_STATUSES = {"已审核", "approved", "audited"}

PUBLIC_STATIC_PATHS = {
    "/entry.html",
    "/summary.html",
    "/coach.html",
    "/consult.html",
    "/principal.html",
    "/coach_feishu.html",
    "/consult_feishu.html",
    "/principal_feishu.html",
    "/admin_config.html",
    "/ops_dashboard.html",
    "/console.html",
    "/xiaomai_dashboard.html",
    "/二维码展示页.html",
    "/qr_entry.png",
    "/qr_summary.png",
    "/footer.js",
    "/jingrui-logo-primary.png",
    "/assets/console-hero.png",
    "/assets/jingrui-logo-primary.png",
    "/inventory_stock.html",
    "/inventory_items.html",
    "/inventory_in.html",
    "/inventory_out.html",
    "/inventory_check.html",
    "/attendance.html",
    "/commission_report.html",
    "/commission_summary_content.html",
    "/quality_center_content.html",
    "/backfill_progress.html",
    "/static/common.js",
    "/static/report_self_service.js",
    "/static/report_rest.js",
    "/static/session_fee_detail.js",
    "/coach_session_fee.html",
    "/static/design-tokens.css",
    "/events_content.html",
}


# Route extension table.
# New features should register here instead of editing AppHandler.do_GET / do_POST.
# Usage in routes/your_module.py:
#   from route_table import register_route
#   @register_route("GET", "/api/your-feature")
#   def your_handler(handler, params): handler.send_json({"ok": True})
import sys as _sys
_script_dir = os.path.dirname(os.path.abspath(__file__))
if _script_dir not in _sys.path:
    _sys.path.insert(0, _script_dir)
from route_table import EXTRA_ROUTES, register_route  # noqa: E402,F401



ROSTER_PUBLIC_FIELDS = ("name", "position", "role", "need_report", "status", "supervisor")


def filter_roster_public(roster_dict):
    if not isinstance(roster_dict, dict):
        return roster_dict
    out = {}
    for campus, people in roster_dict.items():
        if not isinstance(people, list):
            out[campus] = people
            continue
        out[campus] = [
            {k: p.get(k) for k in ROSTER_PUBLIC_FIELDS if k in p}
            for p in people
        ]
    return out

def normalize_campus_name(campus, aliases=None):
    campus = (campus or "").strip()
    return (aliases or {}).get(campus, campus)


def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


from tools.tenant_context import current_tenant, ensure_jingrui_tenant_schema, ensure_tenant_schema, load_tenant_from_config
from tools.quality_constants import QUALITY_EFFECTIVE_FROM


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    base = Path(cfg.get("base_dir", ".")).resolve()
    cfg.setdefault("html_dir", str(base / "html"))
    cfg.setdefault("data_dir", str(base / "data"))
    cfg.setdefault("backup_dir", str(base / "backups"))
    cfg.setdefault("audit_dir", str(base / "audit"))
    cfg.setdefault("db_path", str(Path(cfg["data_dir"]) / "reports.sqlite3"))
    cfg.setdefault("host", "0.0.0.0")
    cfg.setdefault("port", 8899)
    cfg.setdefault("access_token", os.environ.get("DAILY_REPORT_TOKEN", ""))
    cfg.setdefault("campuses", [])
    tenant = load_tenant_from_config(cfg)
    cfg["tenant"] = tenant
    try:
        ensure_tenant_schema(cfg.get("db_path"))
        ensure_jingrui_tenant_schema()
    except Exception:
        pass
    return cfg


class Store:
    def __init__(self, cfg):
        self.cfg = cfg
        for key in ("data_dir", "backup_dir", "audit_dir", "html_dir"):
            Path(cfg[key]).mkdir(parents=True, exist_ok=True)
        self.db_path = cfg["db_path"]
        self.tid = int((cfg.get("tenant") or {}).get("id") or 1)
        self.init_db()

    def connect(self):
        conn = sqlite3.connect(self.db_path, timeout=20)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA busy_timeout=5000")
        return conn

    def init_db(self):
        with self.connect() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS reports (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              date TEXT NOT NULL,
              type TEXT NOT NULL,
              campus TEXT NOT NULL,
              name TEXT NOT NULL,
              role TEXT,
              payload_json TEXT NOT NULL,
              first_submitted_at TEXT NOT NULL,
              submitted_at TEXT NOT NULL,
              revision INTEGER NOT NULL DEFAULT 1,
              source TEXT NOT NULL DEFAULT 'submit',
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              UNIQUE(date, type, campus, name)
            );
            CREATE INDEX IF NOT EXISTS idx_reports_date ON reports(date);
            CREATE INDEX IF NOT EXISTS idx_reports_campus ON reports(campus);
            CREATE TABLE IF NOT EXISTS push_state (
              date TEXT NOT NULL,
              channel TEXT NOT NULL,
              content_hash TEXT NOT NULL,
              pushed_at TEXT NOT NULL,
              success INTEGER NOT NULL,
              response_json TEXT,
              PRIMARY KEY(date, channel, content_hash)
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              action TEXT NOT NULL,
              resource_type TEXT NOT NULL,
              resource_id TEXT,
              report_date TEXT,
              report_type TEXT,
              campus TEXT,
              name TEXT,
              actor_user_id INTEGER,
              actor_name TEXT,
              actor_role TEXT,
              actor_source TEXT,
              success INTEGER NOT NULL DEFAULT 1,
              error TEXT,
              before_json TEXT,
              after_json TEXT,
              meta_json TEXT,
              ip TEXT,
              user_agent TEXT,
              created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_audit_created_at ON audit_logs(created_at);
            CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_logs(action);
            CREATE INDEX IF NOT EXISTS idx_audit_report ON audit_logs(report_date, report_type, campus, name);
            CREATE TABLE IF NOT EXISTS campuses (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              name TEXT NOT NULL UNIQUE,
              principal TEXT,
              sort_order INTEGER NOT NULL DEFAULT 0,
              status TEXT NOT NULL DEFAULT 'active',
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS campus_aliases (
              alias TEXT PRIMARY KEY,
              campus_name TEXT NOT NULL,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS staff_members (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              name TEXT NOT NULL,
              campus TEXT NOT NULL,
              position TEXT,
              role TEXT,
              status TEXT NOT NULL DEFAULT 'active',
              supervisor TEXT,
              need_report INTEGER NOT NULL DEFAULT 1,
              sort_order INTEGER NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              UNIQUE(name, campus, position)
            );
            CREATE INDEX IF NOT EXISTS idx_staff_campus ON staff_members(campus);
            CREATE INDEX IF NOT EXISTS idx_staff_role ON staff_members(role);
            CREATE TABLE IF NOT EXISTS staff_change_log (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              effective_month TEXT NOT NULL,
              change_type TEXT NOT NULL,
              name TEXT NOT NULL,
              old_campus TEXT,
              new_campus TEXT,
              old_value_json TEXT,
              new_value_json TEXT,
              actor_name TEXT,
              actor_source TEXT,
              note TEXT,
              created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_staff_change_month ON staff_change_log(effective_month);
            CREATE INDEX IF NOT EXISTS idx_staff_change_name ON staff_change_log(name);
            CREATE TABLE IF NOT EXISTS campus_targets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              target_month TEXT NOT NULL,
              campus TEXT NOT NULL,
              revenue REAL NOT NULL DEFAULT 0,
              consume REAL NOT NULL DEFAULT 0,
              new_cards REAL NOT NULL DEFAULT 0,
              new_revenue REAL NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              UNIQUE(target_month, campus)
            );
            CREATE TABLE IF NOT EXISTS personal_targets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              target_month TEXT NOT NULL,
              name TEXT NOT NULL,
              campus TEXT NOT NULL,
              role TEXT,
              revenue_target REAL NOT NULL DEFAULT 0,
              consume_target REAL NOT NULL DEFAULT 0,
              visit_count_target REAL NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              UNIQUE(target_month, name, campus)
            );
            CREATE TABLE IF NOT EXISTS system_configs (
              key TEXT PRIMARY KEY,
              value_json TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS data_quality_issues (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              issue_key TEXT NOT NULL UNIQUE,
              issue_date TEXT NOT NULL,
              issue_type TEXT NOT NULL,
              severity TEXT NOT NULL,
              campus TEXT,
              name TEXT,
              role TEXT,
              message TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'open',
              detail_json TEXT,
              first_seen_at TEXT NOT NULL,
              last_seen_at TEXT NOT NULL,
              resolved_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_quality_date ON data_quality_issues(issue_date);
            CREATE INDEX IF NOT EXISTS idx_quality_status ON data_quality_issues(status);
            CREATE TABLE IF NOT EXISTS xiaomai_sync_runs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              sync_type TEXT NOT NULL,
              start_date TEXT,
              end_date TEXT,
              status TEXT NOT NULL,
              campuses_json TEXT,
              started_at TEXT NOT NULL,
              finished_at TEXT,
              totals_json TEXT,
              error TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_xm_sync_started ON xiaomai_sync_runs(started_at);
            CREATE TABLE IF NOT EXISTS xiaomai_students (
              student_id TEXT PRIMARY KEY,
              campus TEXT NOT NULL,
              inst_id TEXT,
              student_name TEXT,
              student_type TEXT,
              phone TEXT,
              class_names TEXT,
              raw_json TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              sync_run_id INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_xm_students_campus ON xiaomai_students(campus);
            CREATE INDEX IF NOT EXISTS idx_xm_students_type ON xiaomai_students(student_type);
            CREATE TABLE IF NOT EXISTS xiaomai_courses (
              course_id TEXT PRIMARY KEY,
              campus TEXT NOT NULL,
              inst_id TEXT,
              course_name TEXT,
              status TEXT,
              course_type TEXT,
              raw_json TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              sync_run_id INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_xm_courses_campus ON xiaomai_courses(campus);
            CREATE TABLE IF NOT EXISTS xiaomai_classes (
              class_id TEXT PRIMARY KEY,
              campus TEXT NOT NULL,
              inst_id TEXT,
              class_name TEXT,
              state TEXT,
              student_num REAL,
              course_names TEXT,
              raw_json TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              sync_run_id INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_xm_classes_campus ON xiaomai_classes(campus);
            CREATE TABLE IF NOT EXISTS xiaomai_roll_calls (
              roll_call_id TEXT PRIMARY KEY,
              campus TEXT NOT NULL,
              inst_id TEXT,
              record_date TEXT,
              student_id TEXT,
              student_name TEXT,
              class_id TEXT,
              class_name TEXT,
              class_state TEXT,
              checked_class_hour REAL NOT NULL DEFAULT 0,
              checked_cost REAL NOT NULL DEFAULT 0,
              teacher_names TEXT,
              raw_json TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              sync_run_id INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_xm_roll_date_campus ON xiaomai_roll_calls(record_date, campus);
            CREATE INDEX IF NOT EXISTS idx_xm_roll_student ON xiaomai_roll_calls(student_id);
            CREATE TABLE IF NOT EXISTS xiaomai_hour_costs (
              hour_cost_id TEXT PRIMARY KEY,
              campus TEXT NOT NULL,
              inst_id TEXT,
              checked_date TEXT,
              student_id TEXT,
              student_name TEXT,
              checked_cost REAL NOT NULL DEFAULT 0,
              checked_purchase_lessons REAL NOT NULL DEFAULT 0,
              checked_gift_lessons REAL NOT NULL DEFAULT 0,
              state TEXT,
              raw_json TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              sync_run_id INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_xm_hour_date_campus ON xiaomai_hour_costs(checked_date, campus);
            CREATE TABLE IF NOT EXISTS xiaomai_trades (
              voucher_id TEXT PRIMARY KEY,
              campus TEXT NOT NULL,
              inst_id TEXT,
              create_date TEXT,
              operation_date TEXT,
              business_state TEXT,
              business_type TEXT,
              payment_type TEXT,
              paid_amount REAL NOT NULL DEFAULT 0,
              receivable_amount REAL NOT NULL DEFAULT 0,
              student_id TEXT,
              student_name TEXT,
              raw_json TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              sync_run_id INTEGER
            );
            CREATE INDEX IF NOT EXISTS idx_xm_trades_create_campus ON xiaomai_trades(create_date, campus);
            CREATE INDEX IF NOT EXISTS idx_xm_trades_state ON xiaomai_trades(business_state, payment_type);
            CREATE TABLE IF NOT EXISTS imported_course_inventory (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              import_batch TEXT NOT NULL,
              campus TEXT NOT NULL,
              student_name TEXT,
              phone TEXT,
              class_names TEXT,
              course_name TEXT,
              course_type TEXT,
              purchased_qty REAL NOT NULL DEFAULT 0,
              gifted_qty REAL NOT NULL DEFAULT 0,
              consumed_qty REAL NOT NULL DEFAULT 0,
              transferred_qty REAL NOT NULL DEFAULT 0,
              calculated_remaining_qty REAL NOT NULL DEFAULT 0,
              sheet_remaining_qty REAL NOT NULL DEFAULT 0,
              remaining_amount REAL NOT NULL DEFAULT 0,
              consume_amount REAL NOT NULL DEFAULT 0,
              expire_date TEXT,
              raw_json TEXT NOT NULL,
              imported_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_imported_inventory_campus ON imported_course_inventory(campus);
            CREATE INDEX IF NOT EXISTS idx_imported_inventory_batch ON imported_course_inventory(import_batch);
            """)
        self.bootstrap_config_tables()


    def ensure_staff_performance_columns(self, conn):
        cols = {r[1] for r in conn.execute("PRAGMA table_info(staff_members)").fetchall()}
        if "performance_salary" not in cols:
            conn.execute("ALTER TABLE staff_members ADD COLUMN performance_salary INTEGER")
        if "performance_pay_cycle" not in cols:
            conn.execute("ALTER TABLE staff_members ADD COLUMN performance_pay_cycle TEXT")

    def audit(self, action, payload, before=None, after=None, success=True, error="", request_meta=None):
        month = datetime.now().strftime("%Y-%m")
        fp = Path(self.cfg["audit_dir"]) / f"audit_{month}.jsonl"
        row = {
            "time": now_text(),
            "action": action,
            "payload": payload,
            "success": bool(success),
            "error": error,
        }
        with open(fp, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.audit_db(action, payload, before=before, after=after, success=success, error=error, request_meta=request_meta)

    def audit_db(self, action, payload, before=None, after=None, success=True, error="", request_meta=None):
        request_meta = request_meta or {}
        actor = request_meta.get("actor") or {}
        resource_type = payload.get("resource_type") or "report"
        resource_id = payload.get("resource_id") or ""
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs
                (action, resource_type, resource_id, report_date, report_type, campus, name,
                 actor_user_id, actor_name, actor_role, actor_source, success, error,
                 before_json, after_json, meta_json, ip, user_agent, created_at, tenant_id)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    action,
                    resource_type,
                    resource_id,
                    payload.get("date", ""),
                    payload.get("type", ""),
                    payload.get("campus", ""),
                    payload.get("name", ""),
                    actor.get("id"),
                    actor.get("name", ""),
                    actor.get("role", ""),
                    request_meta.get("actor_source", "legacy_token"),
                    1 if success else 0,
                    error or "",
                    json.dumps(before, ensure_ascii=False, sort_keys=True) if before is not None else None,
                    json.dumps(after, ensure_ascii=False, sort_keys=True) if after is not None else None,
                    json.dumps(request_meta.get("meta", {}), ensure_ascii=False, sort_keys=True),
                    request_meta.get("ip", ""),
                    request_meta.get("user_agent", ""),
                    now_text(),
                    self.tid,
                ),
            )

    def list_audit_logs(self, limit=100, date="", action="", campus="", name=""):
        limit = min(max(int(limit or 100), 1), 500)
        where = ["tenant_id=?"]
        args = [self.tid]
        if date:
            where.append("report_date=?")
            args.append(date)
        if action:
            where.append("action=?")
            args.append(action)
        if campus:
            where.append("campus=?")
            args.append(campus)
        if name:
            where.append("name=?")
            args.append(name)
        sql = "SELECT * FROM audit_logs"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        with self.connect() as conn:
            rows = conn.execute(sql, args).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            for key in ("before_json", "after_json", "meta_json"):
                if item.get(key):
                    try:
                        item[key] = json.loads(item[key])
                    except Exception:
                        pass
            result.append(item)
        return result

    def table_count(self, table):
        with self.connect() as conn:
            return conn.execute(f"SELECT COUNT(*) AS c FROM {table}").fetchone()["c"]

    def infer_role(self, position):
        text = position or ""
        if "校长" in text:
            return "principal"
        if "顾问" in text or "教务" in text:
            return "consult"
        if "教练" in text or "实习生" in text:
            return "coach"
        if "运营" in text or "人事" in text or "主管" in text:
            return "ops"
        return "staff"

    def normalize_staff_status(self, status):
        return "inactive" if status in {"离职", "停用", "禁用", "inactive"} else "active"

    def bootstrap_config_tables(self):
        """仅允许从 config.json 引导空校区表；人员/目标不得自动读旧 JSON/YAML。"""
        try:
            if self.table_count("campuses") == 0:
                self.import_campuses_from_config()
        except Exception as e:
            self.audit("config_bootstrap_failed", {"resource_type": "config"}, success=False, error=str(e))

    def import_campuses_from_config(self):
        now = now_text()
        with self.connect() as conn:
            for idx, campus in enumerate(self.cfg.get("campuses", []), start=1):
                name = campus.get("name", "")
                if not name:
                    continue
                conn.execute(
                    """
                    INSERT OR IGNORE INTO campuses
                    (name, principal, sort_order, status, created_at, updated_at, tenant_id)
                    VALUES (?,?,?,?,?,?,?)
                    """,
                    (name, campus.get("principal", ""), idx, "active", now, now, self.tid),
                )
            for alias, campus_name in (self.cfg.get("campus_aliases") or {}).items():
                conn.execute(
                    """
                    INSERT OR REPLACE INTO campus_aliases
                    (alias, campus_name, created_at, updated_at, tenant_id)
                    VALUES (?,?,COALESCE((SELECT created_at FROM campus_aliases WHERE alias=? AND tenant_id=?),?),?,?)
                    """,
                    (alias, campus_name, alias, self.tid, now, now, self.tid),
                )

    def import_staff_from_roster(self):
        roster_file = self.cfg.get("roster_file", "")
        if not roster_file or not os.path.exists(roster_file):
            return
        with open(roster_file, "r", encoding="utf-8") as f:
            roster = json.load(f)
        now = now_text()
        with self.connect() as conn:
            for campus, people in (roster or {}).items():
                for idx, person in enumerate(people or [], start=1):
                    name = person.get("name", "")
                    if not name:
                        continue
                    position = person.get("position", "")
                    role = person.get("role") or self.infer_role(position)
                    status = self.normalize_staff_status(person.get("status", "active"))
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO staff_members
                        (name, campus, position, role, status, supervisor, need_report, sort_order, created_at, updated_at, tenant_id)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (
                            name, campus, position, role, status, person.get("supervisor", ""),
                            0 if role in {"ops", "staff"} else 1, idx, now, now, self.tid,
                        ),
                    )

    def import_targets_from_file(self):
        data = load_goals(self.cfg.get("targets_file", ""))
        month = data.get("target_month", "") or datetime.now().strftime("%Y-%m")
        now = now_text()
        with self.connect() as conn:
            for campus, target in (data.get("campus_targets") or {}).items():
                conn.execute(
                    """
                    INSERT OR REPLACE INTO campus_targets
                    (target_month, campus, revenue, consume, new_cards, new_revenue, created_at, updated_at, tenant_id)
                    VALUES (?,?,?,?,?,?,COALESCE((SELECT created_at FROM campus_targets WHERE target_month=? AND campus=? AND tenant_id=?),?),?,?)
                    """,
                    (
                        month, campus, float(target.get("revenue", 0) or 0), float(target.get("consume", 0) or 0),
                        float(target.get("newCards", target.get("new_cards", 0)) or 0),
                        float(target.get("newRevenue", target.get("new_revenue", 0)) or 0),
                        month, campus, self.tid, now, now, self.tid,
                    ),
                )
            for campus, people in (data.get("personal_goals") or {}).items():
                for name, target in (people or {}).items():
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO personal_targets
                        (target_month, name, campus, role, revenue_target, consume_target, visit_count_target, created_at, updated_at)
                        VALUES (?,?,?,?,?,?,?,COALESCE((SELECT created_at FROM personal_targets WHERE target_month=? AND name=? AND campus=?),?),?)
                        """,
                        (
                            month, name, campus, target.get("role", ""),
                            float(target.get("newRevenue", target.get("revenue_target", 0)) or 0),
                            float(target.get("consume", target.get("consume_target", 0)) or 0),
                            float(target.get("visitCount", target.get("visit_count_target", 0)) or 0),
                            month, name, campus, self.tid, now, now, self.tid,
                        ),
                    )

    def get_campuses_config(self):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT name, principal, sort_order, status FROM campuses WHERE tenant_id=? ORDER BY sort_order, id",
                (self.tid,),
            ).fetchall()
            aliases = conn.execute(
                "SELECT alias, campus_name FROM campus_aliases WHERE tenant_id=? ORDER BY alias",
                (self.tid,),
            ).fetchall()
        return {
            "campuses": [dict(r) for r in rows],
            "campus_aliases": {r["alias"]: r["campus_name"] for r in aliases},
        }

    def get_roster_config(self, include_inactive=False):
        sql = "SELECT name, campus, position, role, status, supervisor, need_report, sort_order, base_salary, per_session_rate, commission_rate, coach_level, performance_salary, performance_pay_cycle FROM staff_members WHERE tenant_id=?"
        args = [self.tid]
        if not include_inactive:
            sql += " AND status='active'"
        sql += " ORDER BY campus, sort_order, id"
        with self.connect() as conn:
            rows = conn.execute(sql, args).fetchall()
        roster = {}
        for row in rows:
            roster.setdefault(row["campus"], []).append({
                "name": row["name"],
                "position": row["position"],
                "status": "正式" if row["status"] == "active" else "停用",
                "supervisor": row["supervisor"],
                "role": row["role"],
                "need_report": bool(row["need_report"]),
                "base_salary": row["base_salary"],
                "per_session_rate": row["per_session_rate"],
                "commission_rate": row["commission_rate"],
                "coach_level": row["coach_level"],
                "performance_salary": row["performance_salary"],
                "performance_pay_cycle": row["performance_pay_cycle"],
            })
        return roster

    def get_runtime_aliases(self):
        from lib.runtime_truth import load_campus_aliases
        return load_campus_aliases(self.tid)

    def get_runtime_campus_names(self):
        from lib.runtime_truth import load_active_campuses
        return [c["name"] for c in load_active_campuses(self.tid)]

    def get_runtime_campuses_for_validate(self):
        from lib.runtime_truth import load_active_campuses
        return [{"name": c["name"]} for c in load_active_campuses(self.tid)]

    def get_goals_config(self, target_month=""):
        from lib.runtime_truth import load_goals_compat_view
        return load_goals_compat_view(
            target_month or None,
            aliases=self.get_runtime_aliases(),
            tenant_id=self.tid,
        )

    def get_admin_config(self):
        data = self.get_campuses_config()
        data["roster"] = self.get_roster_config(include_inactive=True)
        data["goals"] = self.get_goals_config()
        return data

    def list_staff_changes(self, effective_month="", name="", limit=100):
        limit = min(max(int(limit or 100), 1), 500)
        where = []
        args = []
        if effective_month:
            where.append("effective_month=?")
            args.append(effective_month)
        if name:
            where.append("name=?")
            args.append(name)
        sql = "SELECT * FROM staff_change_log"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        with self.connect() as conn:
            rows = conn.execute(sql, args).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            for key in ("old_value_json", "new_value_json"):
                if item.get(key):
                    try:
                        item[key] = json.loads(item[key])
                    except Exception:
                        pass
            result.append(item)
        return result

    def flatten_roster_for_change_log(self, roster):
        people = {}
        for campus, rows in (roster or {}).items():
            for idx, person in enumerate(rows or [], start=1):
                name = (person.get("name") or "").strip()
                if not name:
                    continue
                key = name
                if key in people:
                    key = f"{name}|{campus}|{person.get('position', '')}|{idx}"
                role = person.get("role") or self.infer_role(person.get("position", ""))
                people[key] = {
                    "name": name,
                    "campus": campus,
                    "position": person.get("position", ""),
                    "role": role,
                    "status": self.normalize_staff_status(person.get("status", "active")),
                    "supervisor": person.get("supervisor", ""),
                    "need_report": bool(person.get("need_report", True)),
                    "base_salary": person.get("base_salary"),
                    "per_session_rate": person.get("per_session_rate"),
                    "commission_rate": person.get("commission_rate"),
                    "coach_level": person.get("coach_level") or None,
                    "performance_salary": person.get("performance_salary"),
                    "performance_pay_cycle": person.get("performance_pay_cycle"),
                }
        return people

    def staff_change_type(self, field, old_value, new_value):
        if field == "campus":
            return "transfer_campus"
        if field == "status":
            if old_value == "active" and new_value != "active":
                return "leave"
            if old_value != "active" and new_value == "active":
                return "rejoin"
            return "status_change"
        if field in {"base_salary", "per_session_rate", "commission_rate", "coach_level", "performance_salary", "performance_pay_cycle"}:
            return "salary_change"
        if field in {"role", "position"}:
            return "role_change"
        return "staff_change"

    def record_staff_changes(self, conn, before_roster, after_roster, effective_month, request_meta=None):
        before = self.flatten_roster_for_change_log(before_roster)
        after = self.flatten_roster_for_change_log(after_roster)
        actor = (request_meta or {}).get("actor") or {}
        actor_name = actor.get("name") or ""
        actor_source = (request_meta or {}).get("actor_source", "")
        fields = (
            "campus", "position", "role", "status", "supervisor", "need_report",
            "base_salary", "per_session_rate", "commission_rate", "coach_level",
            "performance_salary", "performance_pay_cycle",
        )
        rows = []
        now = now_text()
        for key, new_person in after.items():
            old_person = before.get(key)
            if not old_person:
                rows.append(("hire", new_person["name"], "", new_person.get("campus", ""), {}, new_person))
                continue
            for field in fields:
                old_value = old_person.get(field)
                new_value = new_person.get(field)
                if old_value == new_value:
                    continue
                rows.append((
                    self.staff_change_type(field, old_value, new_value),
                    new_person["name"],
                    old_person.get("campus", ""),
                    new_person.get("campus", ""),
                    {field: old_value},
                    {field: new_value},
                ))
        for key, old_person in before.items():
            if key not in after:
                rows.append(("remove", old_person["name"], old_person.get("campus", ""), "", old_person, {}))
        for change_type, name, old_campus, new_campus, old_value, new_value in rows:
            conn.execute(
                """
                INSERT INTO staff_change_log
                (effective_month, change_type, name, old_campus, new_campus,
                 old_value_json, new_value_json, actor_name, actor_source, note, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    effective_month, change_type, name, old_campus, new_campus,
                    json.dumps(old_value, ensure_ascii=False, sort_keys=True),
                    json.dumps(new_value, ensure_ascii=False, sort_keys=True),
                    actor_name, actor_source, "config_save", now,
                ),
            )
        return len(rows)

    def save_admin_config(self, data, request_meta=None):
        before = self.get_admin_config()
        now = now_text()
        campuses = data.get("campuses", [])
        aliases = data.get("campus_aliases", {})
        roster = data.get("roster", {})
        goals = data.get("goals", {})
        month = goals.get("target_month") or datetime.now().strftime("%Y-%m")
        correction_note = str(
            data.get("correction_note")
            or goals.get("correction_note")
            or ""
        ).strip()
        try:
            from routes.target_governance import get_month_lock
            lock = get_month_lock(month)
            if lock.get("locked") and not correction_note:
                raise ValueError("该目标月份已锁定；如需修改，请填写 correction_note 修正说明")
        except ValueError:
            raise
        except Exception:
            pass
        staff_changes = 0
        with self.connect() as conn:
            conn.execute("DELETE FROM campuses WHERE tenant_id=?", (self.tid,))
            conn.execute("DELETE FROM campus_aliases WHERE tenant_id=?", (self.tid,))
            conn.execute("DELETE FROM staff_members WHERE tenant_id=?", (self.tid,))
            for idx, campus in enumerate(campuses, start=1):
                name = campus.get("name", "").strip()
                if not name:
                    continue
                conn.execute(
                    "INSERT INTO campuses (name, principal, sort_order, status, created_at, updated_at, tenant_id) VALUES (?,?,?,?,?,?,?)",
                    (name, campus.get("principal", ""), int(campus.get("sort_order") or idx), campus.get("status") or "active", now, now, self.tid),
                )
            for alias, campus_name in aliases.items():
                if alias and campus_name:
                    conn.execute(
                        "INSERT INTO campus_aliases (alias, campus_name, created_at, updated_at, tenant_id) VALUES (?,?,?,?,?)",
                        (alias, campus_name, now, now, self.tid),
                    )
            for campus, people in (roster or {}).items():
                for idx, person in enumerate(people or [], start=1):
                    name = person.get("name", "").strip()
                    if not name:
                        continue
                    position = person.get("position", "")
                    role = person.get("role") or self.infer_role(position)
                    status = self.normalize_staff_status(person.get("status", "active"))
                    conn.execute(
                        """
                        INSERT INTO staff_members
                        (name, campus, position, role, status, supervisor, need_report, sort_order, base_salary, per_session_rate, commission_rate, coach_level, performance_salary, performance_pay_cycle, created_at, updated_at, tenant_id)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (
                            name, campus, position, role, status, person.get("supervisor", ""),
                            1 if person.get("need_report", True) else 0, idx,
                            person.get("base_salary"), person.get("per_session_rate"),
                            person.get("commission_rate"), person.get("coach_level") or None,
                            person.get("performance_salary"), person.get("performance_pay_cycle"),
                            now, now, self.tid,
                        ),
                    )
            staff_changes = self.record_staff_changes(conn, before.get("roster", {}), roster, month, request_meta=request_meta)
        if correction_note:
            try:
                from routes.target_governance import _connect as tg_connect, record_target_change
                with tg_connect() as tg:
                    record_target_change(
                        tg, month, "admin_config", "bulk_save",
                        correction_note=correction_note, http=None,
                    )
                    tg.commit()
            except Exception:
                pass
        after = self.get_admin_config()
        self.audit(
            "config_update",
            {"resource_type": "config", "resource_id": "admin_config"},
            before=before,
            after=after,
            request_meta={
                **(request_meta or {}),
                "meta": {**((request_meta or {}).get("meta") or {}), "staff_changes": staff_changes},
            },
        )
        return after

    def list_reports(self, date):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT payload_json FROM reports WHERE date=? AND tenant_id=? ORDER BY submitted_at, id",
                (date, self.tid),
            ).fetchall()
        reports = [json.loads(r["payload_json"]) for r in rows]
        aliases = self.get_runtime_aliases()
        for report in reports:
            report["campus"] = normalize_campus_name(report.get("campus"), aliases)
        return reports

    def get_existing(self, date, rtype, campus, name):
        campus = normalize_campus_name(campus, self.get_runtime_aliases())
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM reports WHERE date=? AND type=? AND campus=? AND name=? AND tenant_id=?",
                (date, rtype, campus, name, self.tid),
            ).fetchone()

    @staticmethod
    def _payload_is_approved(payload):
        payload = payload or {}
        status = str(
            payload.get("status")
            or payload.get("review_status")
            or payload.get("audit_status")
            or payload.get("approval_status")
            or ""
        ).strip()
        if status in APPROVED_REPORT_STATUSES:
            return True
        return bool(payload.get("approved") or payload.get("is_approved"))

    def existing_report_is_approved(self, date, rtype, campus, name):
        existing = self.get_existing(date, rtype, campus, name)
        if not existing:
            return False, None, None
        try:
            payload = json.loads(existing["payload_json"] or "{}")
        except Exception:
            payload = {}
        return self._payload_is_approved(payload), existing, payload

    def upsert_report(self, data, force=False, source="submit", request_meta=None):
        date = data["date"]
        rtype = data["type"]
        data["campus"] = normalize_campus_name(data.get("campus"), self.get_runtime_aliases())
        campus = data["campus"]
        name = data["name"]
        existing = self.get_existing(date, rtype, campus, name)
        before_payload = json.loads(existing["payload_json"]) if existing else None
        if existing and not force:
            self.audit(
                "submit_rejected_duplicate",
                {"date": date, "type": rtype, "campus": campus, "name": name, "resource_type": "report"},
                before=before_payload,
                after=data,
                success=False,
                error="already_submitted",
                request_meta=request_meta,
            )
            return {
                "success": False,
                "already_submitted": True,
                "submitted_at": existing["submitted_at"],
                "message": f"今日已填报（{existing['submitted_at']}），请确认是否修改？"
            }

        submitted_at = data.get("submitted_at") or now_text()
        payload = dict(data)
        payload["submitted_at"] = submitted_at
        payload["first_submitted_at"] = (
            existing["first_submitted_at"] if existing else data.get("first_submitted_at") or submitted_at
        )
        revision = (existing["revision"] + 1) if existing else 1
        payload["revision"] = revision
        text = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        with self.connect() as conn:
            if existing:
                conn.execute(
                    """
                    UPDATE reports
                    SET role=?, payload_json=?, first_submitted_at=?, submitted_at=?,
                        revision=?, source=?, updated_at=?
                    WHERE date=? AND type=? AND campus=? AND name=? AND tenant_id=?
                    """,
                    (
                        payload.get("role", ""), text, payload["first_submitted_at"],
                        submitted_at, revision, source, now_text(),
                        date, rtype, campus, name, self.tid,
                    ),
                )
                action = "update"
            else:
                conn.execute(
                    """
                    INSERT INTO reports
                    (date,type,campus,name,role,payload_json,first_submitted_at,
                     submitted_at,revision,source,created_at,updated_at,tenant_id)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        date, rtype, campus, name, payload.get("role", ""), text,
                        payload["first_submitted_at"], submitted_at, revision, source,
                        now_text(), now_text(), self.tid,
                    ),
                )
                action = "insert"
        self.export_day_json(date)
        self.audit(
            f"report_{action}",
            {"date": date, "type": rtype, "campus": campus, "name": name, "revision": revision, "resource_type": "report"},
            before=before_payload,
            after=payload,
            request_meta=request_meta,
        )
        return {"success": True, "message": "修改成功" if existing else "提交成功", "updated": bool(existing)}

    def export_day_json(self, date):
        reports = self.list_reports(date)
        final = Path(self.cfg["backup_dir"]) / f"{date}.json"
        tmp = final.with_suffix(".json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(reports, f, ensure_ascii=False, indent=2)
        os.replace(tmp, final)

    def expected_reporters(self):
        roster = self.get_roster_config(include_inactive=False)
        expected = []
        for campus, people in roster.items():
            for person in people:
                role = person.get("role") or self.infer_role(person.get("position", ""))
                if not person.get("need_report", True):
                    continue
                if role in {"coach", "consult", "principal"}:
                    expected.append({
                        "campus": campus,
                        "name": person.get("name", ""),
                        "role": role,
                        "position": person.get("position", ""),
                    })
        return expected

    def issue_key(self, date, issue_type, campus="", name="", role="", extra=""):
        raw = "|".join([date, issue_type, campus or "", name or "", role or "", extra or ""])
        return hashlib.sha1(raw.encode("utf-8")).hexdigest()

    def build_quality_issues(self, date):
        if date < QUALITY_EFFECTIVE_FROM:
            return []
        reports = self.list_reports(date)
        campuses_cfg = self.get_campuses_config()
        valid_campuses = {c["name"] for c in campuses_cfg.get("campuses", []) if c.get("status") == "active"}
        expected = self.expected_reporters()
        submitted = {(r.get("campus"), r.get("name"), r.get("type")) for r in reports}
        issues = []

        def add(issue_type, severity, message, campus="", name="", role="", detail=None, extra=""):
            issues.append({
                "issue_key": self.issue_key(date, issue_type, campus, name, role, extra),
                "issue_date": date,
                "issue_type": issue_type,
                "severity": severity,
                "campus": campus,
                "name": name,
                "role": role,
                "message": message,
                "detail": detail or {},
            })

        flag_missing = should_flag_missing_report(date)
        for person in expected:
            key = (person["campus"], person["name"], person["role"])
            if key not in submitted and flag_missing:
                add(
                    "missing_report", "high",
                    f"{person['campus']} {person['name']} 未提交{person['role']}日报",
                    person["campus"], person["name"], person["role"], person,
                )

        seen = set()
        for r in reports:
            campus = r.get("campus", "")
            name = r.get("name", "")
            role = r.get("type", "")
            key = (r.get("date"), role, campus, name)
            if is_rest_report(r):
                seen.add(key)
                continue
            if key in seen:
                add("duplicate_report", "medium", f"{campus} {name} 存在重复日报", campus, name, role, r)
            seen.add(key)
            if campus and valid_campuses and campus not in valid_campuses:
                add("invalid_campus", "high", f"{name} 提交了未知校区：{campus}", campus, name, role, r)
            for field in NUMERIC_FIELDS:
                value = r.get(field)
                if isinstance(value, (int, float)) and value < 0:
                    add("negative_value", "high", f"{campus} {name} 字段 {field} 为负数", campus, name, role, {"field": field, "value": value})
            if role == "principal":
                revenue = float(r.get("revenue") or 0)
                if revenue == 0 and ((r.get("new_amt") or 0) or (r.get("renew_amt") or 0)):
                    add("revenue_mismatch", "medium", f"{campus} 校长新签/续费有数据但官方营收为0", campus, name, role, r)
                if float(r.get("complaint") or 0) > 0 or float(r.get("safety") or 0) > 0:
                    add("risk_event", "high", f"{campus} 有投诉或安全风险", campus, name, role, r)
            if role == "coach":
                if float(r.get("lessons") or 0) > 0 and float(r.get("consume_amt") or 0) == 0 and float(r.get("consume_num") or 0) == 0:
                    add("zero_consume_with_lessons", "medium", f"{campus} {name} 有上课但课消为0", campus, name, role, r)
            if role == "consult":
                trial = float(r.get("trial_count") or 0)
                converted = float(r.get("trial_convert") or 0)
                if converted > trial and trial > 0:
                    add("conversion_overflow", "medium", f"{campus} {name} 体验转化人数大于体验人数", campus, name, role, r)

        principal_revenue = {}
        sales_revenue = {}
        for r in reports:
            campus = r.get("campus", "")
            if r.get("type") == "principal":
                principal_revenue[campus] = principal_revenue.get(campus, 0) + float(r.get("revenue") or 0)
            elif r.get("type") == "consult":
                sales_revenue[campus] = sales_revenue.get(campus, 0) + float(r.get("new_amt") or 0) + float(r.get("renew_amt") or 0)
            elif r.get("type") == "coach":
                sales_revenue[campus] = sales_revenue.get(campus, 0) + float(r.get("new_sign") or 0) + float(r.get("renew_revenue") or 0)
        for campus, sales in sales_revenue.items():
            if sales > 0 and principal_revenue.get(campus, 0) == 0:
                principal_rest = any(
                    r.get("type") == "principal" and r.get("campus") == campus and is_rest_report(r)
                    for r in reports
                )
                if not principal_rest:
                    add("official_revenue_missing", "high", f"{campus} 有销售收入但校长官方营收为0", campus, "", "principal", {"sales": sales})
        issues.extend(evaluate_field_quality_rules(self, date, reports))
        return issues

    def persist_quality_issues(self, date):
        issues = self.build_quality_issues(date)
        now = now_text()
        keys = {i["issue_key"] for i in issues}
        with self.connect() as conn:
            for i in issues:
                conn.execute(
                    """
                    INSERT INTO data_quality_issues
                    (issue_key, issue_date, issue_type, severity, campus, name, role, message, status, detail_json, first_seen_at, last_seen_at, tenant_id)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(issue_key) DO UPDATE SET
                      severity=excluded.severity,
                      message=excluded.message,
                      detail_json=excluded.detail_json,
                      status=CASE
                        WHEN data_quality_issues.status='resolved' AND COALESCE(data_quality_issues.resolved_by,'')='system' THEN 'resolved'
                        WHEN data_quality_issues.status='resolved' THEN 'open'
                        ELSE data_quality_issues.status
                      END,
                      last_seen_at=excluded.last_seen_at,
                      resolved_at=CASE
                        WHEN data_quality_issues.status='resolved' AND COALESCE(data_quality_issues.resolved_by,'')='system' THEN data_quality_issues.resolved_at
                        WHEN data_quality_issues.status='resolved' THEN NULL
                        ELSE data_quality_issues.resolved_at
                      END
                    """,
                    (
                        i["issue_key"], i["issue_date"], i["issue_type"], i["severity"], i.get("campus", ""),
                        i.get("name", ""), i.get("role", ""), i["message"], "open",
                        json.dumps(i.get("detail", {}), ensure_ascii=False, sort_keys=True), now, now, self.tid,
                    ),
                )
            rows = conn.execute("SELECT issue_key FROM data_quality_issues WHERE issue_date=? AND status!='resolved' AND tenant_id=?", (date, self.tid)).fetchall()
            for row in rows:
                if row["issue_key"] not in keys:
                    conn.execute(
                        "UPDATE data_quality_issues SET status='resolved', resolved_at=?, last_seen_at=? WHERE issue_key=? AND tenant_id=?",
                        (now, now, row["issue_key"], self.tid),
                    )
        return issues

    def list_quality_issues(self, date="", status="open", limit=200):
        try:
            limit = min(max(int(limit or 200), 1), 1000)
        except (TypeError, ValueError):
            limit = 200
        where = ["tenant_id=?"]
        args = [self.tid]
        if date:
            where.append("issue_date=?")
            args.append(date)
        if status:
            where.append("status=?")
            args.append(status)
        if status == "open":
            where.append("issue_date >= ?")
            args.append(QUALITY_EFFECTIVE_FROM)
        sql = "SELECT * FROM data_quality_issues"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY CASE severity WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END, last_seen_at DESC LIMIT ?"
        args.append(limit)
        with self.connect() as conn:
            rows = conn.execute(sql, args).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            if item.get("detail_json"):
                try:
                    item["detail_json"] = json.loads(item["detail_json"])
                except Exception:
                    pass
            result.append(item)
        return result

    def data_quality(self, date):
        issues = self.persist_quality_issues(date)
        reports = self.list_reports(date)
        return {
            "date": date,
            "reports_count": len(reports),
            "issues_count": len(issues),
            "open_issues": self.list_quality_issues(date=date, status="open"),
            "ok": len(issues) == 0,
        }

    def date_range(self, start_date, end_date):
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        dates = []
        cur = start
        while cur <= end:
            dates.append(cur.strftime("%Y-%m-%d"))
            cur = datetime.fromtimestamp(cur.timestamp() + 86400)
        return dates

    def analytics_range(self, start_date, end_date):
        dates = self.date_range(start_date, end_date)
        campus_names = [c["name"] for c in self.get_campuses_config().get("campuses", []) if c.get("status") == "active"]
        totals = {"reports": 0, "revenue": 0, "consume": 0, "new_revenue": 0, "refund": 0,
                  "attendance": 0, "hours": 0,
                  "trial_count": 0, "trial_convert": 0, "leads": 0, "referral": 0,
                  "new_num": 0, "renew_num": 0, "visit_count": 0, "new_cards": 0}
        by_date = []
        by_campus = {c: {"revenue": 0, "consume": 0, "new_revenue": 0, "reports": 0, "issues": 0} for c in campus_names}
        role_counts = {"coach": 0, "consult": 0, "principal": 0}
        issue_summary = {"high": 0, "medium": 0, "low": 0}
        from datetime import date as _date
        today_str = _date.today().isoformat()
        for date in dates:
            reports = self.list_reports(date)
            day = {"date": date, "reports": len(reports), "revenue": 0, "consume": 0, "new_revenue": 0, "refund": 0, "issues": 0}
            issues = self.persist_quality_issues(date)
            day["issues"] = len(issues)
            for issue in issues:
                if issue.get("issue_type") == "missing_report":
                    continue  # 缺报不计入问题分布，只体现数据/系统异常
                issue_summary[issue.get("severity", "low")] = issue_summary.get(issue.get("severity", "low"), 0) + 1
                campus = issue.get("campus") or "未分配"
                by_campus.setdefault(campus, {"revenue": 0, "consume": 0, "new_revenue": 0, "reports": 0, "issues": 0})
                by_campus[campus]["issues"] += 1
            for r in reports:
                campus = r.get("campus") or "未分配"
                by_campus.setdefault(campus, {"revenue": 0, "consume": 0, "new_revenue": 0, "reports": 0, "issues": 0})
                by_campus[campus]["reports"] += 1
                role_counts[r.get("type", "")] = role_counts.get(r.get("type", ""), 0) + 1
                if r.get("type") == "principal":
                    val = float(r.get("revenue") or 0)
                    refund = float(r.get("refund_amount") or 0)
                    day["revenue"] += val
                    day["refund"] += refund
                    by_campus[campus]["revenue"] += val
                    totals["leads"] += int(r.get("leads") or 0)
                    totals["trial_convert"] += int(r.get("trial_convert") or 0)
                    totals["referral"] += int(r.get("referral") or 0)
                    totals["renew_num"] += int(r.get("renew_num") or 0)
                elif r.get("type") == "coach":
                    consume = float(r.get("consume_amt") or 0)
                    new_rev = float(r.get("new_sign") or 0) + float(r.get("renew_revenue") or 0)
                    day["consume"] += consume
                    day["new_revenue"] += new_rev
                    totals["attendance"] += float(r.get("consume_num") or 0)
                    totals["hours"] += float(r.get("consume_hours") or 0)
                    totals["trial_count"] += int(r.get("trial_count") or 0)
                    totals["trial_convert"] += int(r.get("trial_convert") or 0)
                    totals["leads"] += int(r.get("leads") or 0)
                    totals["referral"] += int(r.get("referral") or 0)
                    totals["renew_num"] += int(r.get("renew_num") or 0)
                    totals["new_cards"] += int(r.get("new_cards") or 0)
                    by_campus[campus]["consume"] += consume
                    by_campus[campus]["new_revenue"] += new_rev
                elif r.get("type") == "consult":
                    new_rev = float(r.get("new_amt") or 0) + float(r.get("renew_amt") or 0)
                    refund = float(r.get("refund_amount") or 0)
                    day["new_revenue"] += new_rev
                    day["refund"] += refund
                    totals["trial_count"] += int(r.get("trial_count") or 0)
                    totals["trial_convert"] += int(r.get("trial_convert") or 0)
                    totals["leads"] += int(r.get("leads") or 0) + int(r.get("new_leads") or 0)
                    totals["referral"] += int(r.get("referral") or 0)
                    totals["new_num"] += int(r.get("new_num") or 0)
                    totals["renew_num"] += int(r.get("renew_num") or 0)
                    totals["visit_count"] += int(r.get("visit_count") or 0)
                    totals["new_cards"] += int(r.get("new_cards") or 0)
                    by_campus[campus]["new_revenue"] += new_rev
            totals["reports"] += day["reports"]
            totals["revenue"] += day["revenue"]
            totals["consume"] += day["consume"]
            totals["new_revenue"] += day["new_revenue"]
            totals["refund"] += day["refund"]
            by_date.append(day)
        campus_rank = sorted(
            [{"campus": k, **v} for k, v in by_campus.items()],
            key=lambda x: (x.get("revenue", 0), x.get("consume", 0), x.get("new_revenue", 0)),
            reverse=True,
        )
        return {
            "start_date": start_date,
            "end_date": end_date,
            "totals": totals,
            "by_date": by_date,
            "by_campus": campus_rank,
            "role_counts": role_counts,
            "issue_summary": issue_summary,
        }

    def xiaomai_status(self):
        tables = [
            "xiaomai_students", "xiaomai_classes", "xiaomai_courses",
            "xiaomai_roll_calls", "xiaomai_hour_costs", "xiaomai_trades",
        ]
        counts = {}
        with self.connect() as conn:
            for table in tables:
                counts[table] = conn.execute(f"SELECT COUNT(*) AS c FROM {table}").fetchone()["c"]
            rows = conn.execute(
                """
                SELECT id, sync_type, start_date, end_date, status, campuses_json,
                       started_at, finished_at, totals_json, error
                FROM xiaomai_sync_runs
                ORDER BY id DESC
                LIMIT 12
                """
            ).fetchall()
        runs = []
        for row in rows:
            item = dict(row)
            for key in ("campuses_json", "totals_json"):
                if item.get(key):
                    try:
                        item[key.replace("_json", "")] = json.loads(item[key])
                    except Exception:
                        item[key.replace("_json", "")] = item[key]
                item.pop(key, None)
            runs.append(item)
        return {"success": True, "checked_at": now_text(), "counts": counts, "sync_runs": runs}

    @staticmethod
    def _xiaomai_rollcall_window(conn):
        row = conn.execute(
            "SELECT MAX(record_date) AS end_date FROM xiaomai_roll_calls WHERE class_state='ATTEND'"
        ).fetchone()
        end_date = (row["end_date"] if row else None) or datetime.now().strftime("%Y-%m-%d")
        try:
            start_dt = datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=27)
        except Exception:
            start_dt = datetime.now() - timedelta(days=27)
        return start_dt.strftime("%Y-%m-%d"), end_date

    @staticmethod
    def _xiaomai_load_rollcall_days(conn, start_date, end_date):
        rows = conn.execute(
            """
            SELECT student_id, COUNT(DISTINCT record_date) AS attend_days
            FROM xiaomai_roll_calls
            WHERE class_state='ATTEND' AND record_date >= ? AND record_date <= ?
            GROUP BY student_id
            """,
            (start_date, end_date),
        ).fetchall()
        return {row["student_id"]: int(row["attend_days"] or 0) for row in rows}

    @staticmethod
    def _xiaomai_weekly_practice_from_days(attend_days):
        days = int(attend_days or 0)
        if days <= 0:
            return 0
        bucket = min(4, max(1, round(days / 4.0)))
        return bucket

    @staticmethod
    def _xiaomai_weekly_practice_label(count):
        if count <= 0:
            return "近4周未上课"
        if count >= 4:
            return "一周4练+"
        return f"一周{count}练"

    def xiaomai_students_profile(self, campus="", status="", q="", limit=300, page=1):
        status_map = {
            "normal": "NORMAL",
            "在读": "NORMAL",
            "potential": "POTENTIAL",
            "潜在": "POTENTIAL",
            "history": "HISTORY",
            "历史": "HISTORY",
        }
        status_value = status_map.get((status or "").strip(), (status or "").strip())
        limit = min(max(int(limit or 300), 0), 1000)
        page = max(int(page or 1), 1)
        offset = (page - 1) * limit if limit else 0
        where = []
        args = []
        if campus:
            where.append("campus=?")
            args.append(campus)
        if status_value:
            where.append("student_type=?")
            args.append(status_value)
        if q:
            where.append("(student_name LIKE ? OR phone LIKE ? OR class_names LIKE ?)")
            like = f"%{q}%"
            args.extend([like, like, like])
        where_sql = (" WHERE " + " AND ".join(where)) if where else ""
        with self.connect() as conn:
            summary_rows = conn.execute(
                """
                SELECT campus,
                       COUNT(*) AS total,
                       SUM(CASE WHEN student_type='NORMAL' THEN 1 ELSE 0 END) AS normal,
                       SUM(CASE WHEN student_type='POTENTIAL' THEN 1 ELSE 0 END) AS potential,
                       SUM(CASE WHEN student_type='HISTORY' THEN 1 ELSE 0 END) AS history
                FROM xiaomai_students
                GROUP BY campus
                ORDER BY campus
                """
            ).fetchall()
            filtered_total = conn.execute(
                f"SELECT COUNT(*) AS c FROM xiaomai_students{where_sql}",
                args,
            ).fetchone()["c"]
            if limit:
                rows = conn.execute(
                    f"""
                    SELECT s.student_id, s.campus, s.student_name, s.student_type, s.phone, s.class_names, s.raw_json,
                           r.last_class_date, r.attend_count, r.class_hours, r.consume_cost,
                           t.last_trade_date, t.paid_income, t.paid_expense
                    FROM xiaomai_students s
                    LEFT JOIN (
                      SELECT student_id,
                             MAX(record_date) AS last_class_date,
                             COUNT(CASE WHEN class_state='ATTEND' THEN 1 END) AS attend_count,
                             SUM(CASE WHEN class_state='ATTEND' THEN checked_class_hour ELSE 0 END) AS class_hours,
                             SUM(CASE WHEN class_state='ATTEND' THEN checked_cost ELSE 0 END) AS consume_cost
                      FROM xiaomai_roll_calls
                      GROUP BY student_id
                    ) r ON r.student_id=s.student_id
                    LEFT JOIN (
                      SELECT student_id,
                             MAX(create_date) AS last_trade_date,
                             SUM(CASE WHEN business_state='PAID' AND payment_type='INCOME' THEN paid_amount ELSE 0 END) AS paid_income,
                             SUM(CASE WHEN business_state='PAID' AND payment_type='EXPENSE' THEN paid_amount ELSE 0 END) AS paid_expense
                      FROM xiaomai_trades
                      GROUP BY student_id
                    ) t ON t.student_id=s.student_id
                    {where_sql}
                    ORDER BY s.campus, CASE s.student_type WHEN 'NORMAL' THEN 1 WHEN 'POTENTIAL' THEN 2 ELSE 3 END, s.student_name
                    LIMIT ? OFFSET ?
                    """,
                    args + [limit, offset],
                ).fetchall()
            else:
                rows = []
            summary = []
            totals = {"total": 0, "normal": 0, "potential": 0, "history": 0}
            for row in summary_rows:
                item = {
                    "campus": row["campus"],
                    "total": int(row["total"] or 0),
                    "normal": int(row["normal"] or 0),
                    "potential": int(row["potential"] or 0),
                    "history": int(row["history"] or 0),
                }
                for key in totals:
                    totals[key] += item[key]
                summary.append(item)

            weekly_freq_start, weekly_freq_end = self._xiaomai_rollcall_window(conn)
            rollcall_days = self._xiaomai_load_rollcall_days(conn, weekly_freq_start, weekly_freq_end)
            weekly_freq_totals = {"0": 0, "1": 0, "2": 0, "3": 0, "4": 0}
            for row in conn.execute(
                "SELECT campus, student_id, student_type FROM xiaomai_students"
            ).fetchall():
                if (row["student_type"] or "") != "NORMAL":
                    continue
                freq = self._xiaomai_weekly_practice_from_days(rollcall_days.get(row["student_id"], 0))
                key = str(freq)
                weekly_freq_totals[key] = weekly_freq_totals.get(key, 0) + 1
                for item in summary:
                    if item["campus"] == row["campus"]:
                        wf = item.setdefault("weekly_freq", {"0": 0, "1": 0, "2": 0, "3": 0, "4": 0})
                        wf[key] = wf.get(key, 0) + 1
                        break
            for item in summary:
                item.setdefault("weekly_freq", {"0": 0, "1": 0, "2": 0, "3": 0, "4": 0})

        def ms_to_date(value):
            try:
                return datetime.fromtimestamp(int(value) / 1000).strftime("%Y-%m-%d")
            except Exception:
                return ""

        students = []
        for row in rows:
            try:
                raw = json.loads(row["raw_json"] or "{}")
            except Exception:
                raw = {}
            students.append({
                "student_id": row["student_id"],
                "campus": row["campus"],
                "student_name": row["student_name"],
                "student_type": row["student_type"],
                "phone": row["phone"],
                "class_names": row["class_names"],
                "gender": raw.get("gender", ""),
                "grade": raw.get("grade", ""),
                "birthday": ms_to_date(raw.get("birthday")),
                "created_date": ms_to_date(raw.get("createTime")),
                "updated_date": ms_to_date(raw.get("updateTime")),
                "last_class_date": row["last_class_date"] or "",
                "attend_count": int(row["attend_count"] or 0),
                "class_hours": round(float(row["class_hours"] or 0), 1),
                "consume_cost": round(float(row["consume_cost"] or 0), 2),
                "last_trade_date": row["last_trade_date"] or "",
                "paid_net": round(float(row["paid_income"] or 0) - float(row["paid_expense"] or 0), 2),
                "weekly_practice": self._xiaomai_weekly_practice_from_days(rollcall_days.get(row["student_id"], 0)),
                "weekly_practice_label": self._xiaomai_weekly_practice_label(
                    self._xiaomai_weekly_practice_from_days(rollcall_days.get(row["student_id"], 0))
                ),
                "weekly_attend_days": int(rollcall_days.get(row["student_id"], 0) or 0),
            })
        return {
            "success": True,
            "generated_at": now_text(),
            "filters": {"campus": campus, "status": status, "q": q, "limit": limit, "page": page},
            "pagination": {
                "page": page,
                "page_size": limit,
                "total": int(filtered_total or 0),
                "total_pages": int(((filtered_total or 0) + limit - 1) // limit) if limit else 0,
                "has_prev": page > 1 and bool(limit),
                "has_next": bool(limit) and page * limit < int(filtered_total or 0),
            },
            "totals": totals,
            "by_campus": summary,
            "weekly_freq_totals": weekly_freq_totals,
            "weekly_freq_window": {"start": weekly_freq_start, "end": weekly_freq_end},
            "weekly_freq_note": f"在读学员近4周实际上课频次（{weekly_freq_start}～{weekly_freq_end}，上课日÷4 估算周练）",
            "students": students,
        }

    def xiaomai_dashboard(self, date):
        reports = self.list_reports(date)
        campus_names = [c["name"] for c in self.get_campuses_config().get("campuses", []) if c.get("status") == "active"]
        campus_set = set(campus_names)
        by_campus = {
            c: {
                "students_total": 0, "students_normal": 0, "students_potential": 0, "students_history": 0,
                "roll_call_cost": 0, "roll_call_hours": 0, "roll_call_students": 0, "roll_call_records": 0,
                "hour_cost": 0, "hour_lessons": 0,
                "trade_paid_income": 0, "trade_paid_expense": 0, "trade_net": 0,
                "daily_consume": 0, "daily_hours": 0, "daily_students": 0, "daily_revenue": 0,
            }
            for c in campus_names
        }

        with self.connect() as conn:
            student_rows = conn.execute(
                """
                SELECT campus, student_type, COUNT(*) AS c
                FROM xiaomai_students
                GROUP BY campus, student_type
                """
            ).fetchall()
            roll_rows = conn.execute(
                """
                SELECT campus,
                       SUM(CASE WHEN class_state='ATTEND' THEN checked_cost ELSE 0 END) AS cost,
                       SUM(CASE WHEN class_state='ATTEND' THEN checked_class_hour ELSE 0 END) AS hours,
                       COUNT(DISTINCT CASE WHEN class_state='ATTEND' THEN student_id END) AS students,
                       COUNT(*) AS records
                FROM xiaomai_roll_calls
                WHERE record_date=?
                GROUP BY campus
                """,
                (date,),
            ).fetchall()
            hour_rows = conn.execute(
                """
                SELECT campus, SUM(checked_cost) AS cost,
                       SUM(checked_purchase_lessons + checked_gift_lessons) AS lessons
                FROM xiaomai_hour_costs
                WHERE checked_date=? AND (state='' OR state='VALID')
                GROUP BY campus
                """,
                (date,),
            ).fetchall()
            trade_rows = conn.execute(
                """
                SELECT campus,
                       SUM(CASE WHEN business_state='PAID' AND payment_type='INCOME' THEN paid_amount ELSE 0 END) AS income,
                       SUM(CASE WHEN business_state='PAID' AND payment_type='EXPENSE' THEN paid_amount ELSE 0 END) AS expense
                FROM xiaomai_trades
                WHERE create_date=?
                GROUP BY campus
                """,
                (date,),
            ).fetchall()
            latest_sync = conn.execute(
                """
                SELECT id, sync_type, start_date, end_date, status, started_at, finished_at, totals_json, error
                FROM xiaomai_sync_runs
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()

        def ensure(campus):
            if campus not in by_campus:
                by_campus[campus] = {
                    "students_total": 0, "students_normal": 0, "students_potential": 0, "students_history": 0,
                    "roll_call_cost": 0, "roll_call_hours": 0, "roll_call_students": 0, "roll_call_records": 0,
                    "hour_cost": 0, "hour_lessons": 0,
                    "trade_paid_income": 0, "trade_paid_expense": 0, "trade_net": 0,
                    "daily_consume": 0, "daily_hours": 0, "daily_students": 0, "daily_revenue": 0,
                }
            return by_campus[campus]

        for row in student_rows:
            campus = row["campus"] or "未分配"
            item = ensure(campus)
            count = int(row["c"] or 0)
            item["students_total"] += count
            stype = (row["student_type"] or "").upper()
            if stype in {"NORMAL", "FORMAL", "在读"}:
                item["students_normal"] += count
            elif stype in {"POTENTIAL", "POTENTIAL_STUDENT", "LEADS", "潜在"}:
                item["students_potential"] += count
            elif stype in {"HISTORY", "HISTORICAL", "INVALID", "历史"}:
                item["students_history"] += count

        for row in roll_rows:
            item = ensure(row["campus"] or "未分配")
            item["roll_call_cost"] = float(row["cost"] or 0)
            item["roll_call_hours"] = float(row["hours"] or 0)
            item["roll_call_students"] = int(row["students"] or 0)
            item["roll_call_records"] = int(row["records"] or 0)
        for row in hour_rows:
            item = ensure(row["campus"] or "未分配")
            item["hour_cost"] = float(row["cost"] or 0)
            item["hour_lessons"] = float(row["lessons"] or 0)
        for row in trade_rows:
            item = ensure(row["campus"] or "未分配")
            income = float(row["income"] or 0)
            expense = float(row["expense"] or 0)
            item["trade_paid_income"] = income
            item["trade_paid_expense"] = expense
            item["trade_net"] = income - expense

        for report in reports:
            campus = report.get("campus") or "未分配"
            item = ensure(campus)
            if report.get("type") == "coach":
                item["daily_consume"] += float(report.get("consume_amt") or 0)
                item["daily_hours"] += float(report.get("consume_hours") or 0)
                item["daily_students"] += float(report.get("consume_num") or 0)
            elif report.get("type") == "principal":
                item["daily_revenue"] += float(report.get("revenue") or 0)

        anomalies = []
        for campus, item in by_campus.items():
            if campus_set and campus not in campus_set and campus != "未分配":
                campus_names.append(campus)
            consume_gap = item["daily_consume"] - item["roll_call_cost"]
            revenue_gap = item["daily_revenue"] - item["trade_net"]
            item["consume_gap"] = consume_gap
            item["revenue_gap"] = revenue_gap
            if item["daily_consume"] > 0 and item["roll_call_records"] == 0:
                anomalies.append({"severity": "high", "campus": campus, "type": "日报有课消但小麦无上课记录", "message": f"{campus} 日报课消 {item['daily_consume']:.2f}，小麦上课记录为0"})
            if item["roll_call_records"] > 0 and item["daily_consume"] == 0:
                anomalies.append({"severity": "high", "campus": campus, "type": "小麦有上课但日报无课消", "message": f"{campus} 小麦上课记录 {item['roll_call_records']} 条，日报课消为0"})
            if item["daily_consume"] > 0 and abs(consume_gap) / max(item["daily_consume"], 1) > 0.3:
                anomalies.append({"severity": "medium", "campus": campus, "type": "课消差异过大", "message": f"{campus} 日报课消与小麦课消差异 {consume_gap:.2f}"})
            if item["daily_revenue"] > 0 and abs(revenue_gap) / max(item["daily_revenue"], 1) > 0.3:
                anomalies.append({"severity": "medium", "campus": campus, "type": "营收差异过大", "message": f"{campus} 日报营收与小麦订单净额差异 {revenue_gap:.2f}"})

        totals = {
            "students_total": sum(v["students_total"] for v in by_campus.values()),
            "students_normal": sum(v["students_normal"] for v in by_campus.values()),
            "students_potential": sum(v["students_potential"] for v in by_campus.values()),
            "students_history": sum(v["students_history"] for v in by_campus.values()),
            "roll_call_cost": sum(v["roll_call_cost"] for v in by_campus.values()),
            "roll_call_hours": sum(v["roll_call_hours"] for v in by_campus.values()),
            "roll_call_students": sum(v["roll_call_students"] for v in by_campus.values()),
            "trade_net": sum(v["trade_net"] for v in by_campus.values()),
            "daily_consume": sum(v["daily_consume"] for v in by_campus.values()),
            "daily_revenue": sum(v["daily_revenue"] for v in by_campus.values()),
        }
        latest = dict(latest_sync) if latest_sync else None
        if latest and latest.get("totals_json"):
            try:
                latest["totals"] = json.loads(latest.pop("totals_json"))
            except Exception:
                latest["totals"] = latest.pop("totals_json")
        inventory = self.xiaomai_inventory_snapshot()
        return {
            "success": True,
            "date": date,
            "generated_at": now_text(),
            "note": "小麦数据为只读核对口径，不写回小麦，不改变日报填报流程。",
            "totals": totals,
            "by_campus": [{"campus": k, **v} for k, v in sorted(by_campus.items())],
            "anomalies": anomalies,
            "latest_sync": latest,
            "inventory": inventory,
        }

    def xiaomai_inventory_snapshot(self):
        by_business = {}
        campus_summary = {}
        unknown_orders = []
        all_unit_prices = []
        aliases = self.get_runtime_aliases()

        def ensure_business(business_no, campus="", student_id="", student_name=""):
            item = by_business.setdefault(business_no, {
                "business_no": business_no,
                "campus": campus,
                "student_id": student_id,
                "student_name": student_name,
                "paid_income": 0.0,
                "paid_expense": 0.0,
                "consumed_lessons": 0.0,
                "consumed_cost": 0.0,
                "unit_prices": [],
            })
            if campus and not item["campus"]:
                item["campus"] = campus
            if student_id and not item["student_id"]:
                item["student_id"] = student_id
            if student_name and not item["student_name"]:
                item["student_name"] = student_name
            return item

        with self.connect() as conn:
            trades = conn.execute(
                """
                SELECT campus, business_state, payment_type, paid_amount, student_id, student_name, raw_json
                FROM xiaomai_trades
                WHERE business_state='PAID'
                """
            ).fetchall()
            costs = conn.execute(
                """
                SELECT campus, student_id, student_name, checked_cost,
                       checked_purchase_lessons, checked_gift_lessons, raw_json
                FROM xiaomai_hour_costs
                WHERE state='' OR state='VALID'
                """
            ).fetchall()
            imported_rows = conn.execute(
                """
                WITH latest AS (
                  SELECT campus, MAX(import_batch) AS import_batch
                  FROM imported_course_inventory
                  GROUP BY campus
                )
                SELECT i.campus,
                       COUNT(*) AS rows_count,
                       COUNT(DISTINCT CASE
                         WHEN TRIM(COALESCE(i.phone,''))!='' THEN 'P:' || TRIM(i.phone)
                         ELSE 'N:' || TRIM(COALESCE(i.student_name,''))
                       END) AS student_count,
                       SUM(purchased_qty) AS purchased_qty,
                       SUM(gifted_qty) AS gifted_qty,
                       SUM(consumed_qty) AS consumed_qty,
                       SUM(transferred_qty) AS transferred_qty,
                       SUM(calculated_remaining_qty) AS remaining_qty,
                       SUM(remaining_amount) AS remaining_amount,
                       MAX(imported_at) AS imported_at,
                       MAX(i.import_batch) AS import_batch
                FROM imported_course_inventory i
                JOIN latest l ON l.campus=i.campus AND l.import_batch=i.import_batch
                GROUP BY i.campus
                """
            ).fetchall()
            imported_unique_total = conn.execute(
                """
                WITH latest AS (
                  SELECT campus, MAX(import_batch) AS import_batch
                  FROM imported_course_inventory
                  GROUP BY campus
                )
                SELECT COUNT(DISTINCT CASE
                         WHEN TRIM(COALESCE(i.phone,''))!='' THEN 'P:' || TRIM(i.phone)
                         ELSE 'N:' || TRIM(COALESCE(i.student_name,''))
                       END) AS c
                FROM imported_course_inventory i
                JOIN latest l ON l.campus=i.campus AND l.import_batch=i.import_batch
                """
            ).fetchone()["c"]
            imported_latest = conn.execute(
                """
                WITH latest AS (
                  SELECT campus, MAX(import_batch) AS import_batch
                  FROM imported_course_inventory
                  GROUP BY campus
                )
                SELECT MAX(i.imported_at) AS imported_at
                FROM imported_course_inventory i
                JOIN latest l ON l.campus=i.campus AND l.import_batch=i.import_batch
                """
            ).fetchone()
            baseline_date = (imported_latest["imported_at"] or "")[:10] if imported_latest else ""
            daily_rows = conn.execute(
                """
                SELECT date, payload_json
                FROM reports
                WHERE type='教练'
                  AND date >= ?
                  AND tenant_id=?
                """,
                (baseline_date, self.tid),
            ).fetchall() if baseline_date else []

        for row in trades:
            try:
                raw = json.loads(row["raw_json"] or "{}")
            except Exception:
                raw = {}
            business_no = raw.get("businessNo") or raw.get("voucherId") or ""
            if not business_no:
                continue
            item = ensure_business(business_no, row["campus"], row["student_id"], row["student_name"])
            amount = float(row["paid_amount"] or 0)
            if row["payment_type"] == "EXPENSE":
                item["paid_expense"] += amount
            else:
                item["paid_income"] += amount

        for row in costs:
            try:
                raw = json.loads(row["raw_json"] or "{}")
            except Exception:
                raw = {}
            info = raw.get("courseCostInfo") or {}
            business_no = info.get("businessNo") or raw.get("businessNo") or ""
            if not business_no:
                continue
            item = ensure_business(business_no, row["campus"], row["student_id"], row["student_name"])
            lessons = float(row["checked_purchase_lessons"] or 0) + float(row["checked_gift_lessons"] or 0)
            cost = float(row["checked_cost"] or 0)
            item["consumed_lessons"] += lessons
            item["consumed_cost"] += cost
            price = float(info.get("price") or 0)
            if price > 0:
                item["unit_prices"].append(price)
                all_unit_prices.append(price)

        all_unit_prices.sort()
        def percentile(values, ratio, fallback):
            if not values:
                return fallback
            idx = int((len(values) - 1) * ratio)
            return float(values[idx])

        low_price = percentile(all_unit_prices, 0.25, 60.0)
        mid_price = percentile(all_unit_prices, 0.50, 85.0)
        high_price = percentile(all_unit_prices, 0.75, 100.0)
        price_model = {
            "low_unit_price": round(low_price, 2),
            "mid_unit_price": round(mid_price, 2),
            "high_unit_price": round(high_price, 2),
            "sample_count": len(all_unit_prices),
        }
        details = []
        for item in by_business.values():
            campus = item["campus"] or "未分配"
            campus_item = campus_summary.setdefault(campus, {
                "campus": campus,
                "estimated_purchased_lessons": 0.0,
                "consumed_lessons": 0.0,
                "ledger_consumed_lessons": 0.0,
                "estimated_remaining_lessons": 0.0,
                "paid_net": 0.0,
                "unknown_order_amount": 0.0,
                "projected_remaining_low": 0.0,
                "projected_remaining_mid": 0.0,
                "projected_remaining_high": 0.0,
                "negative_count": 0,
                "low_count": 0,
                "student_count": set(),
            })
            paid_net = item["paid_income"] - item["paid_expense"]
            item["paid_net"] = paid_net
            campus_item["paid_net"] += paid_net
            campus_item["ledger_consumed_lessons"] += item["consumed_lessons"]
            if item["student_id"]:
                campus_item["student_count"].add(item["student_id"])

            unit_price = 0.0
            if item["unit_prices"]:
                unit_price = item["consumed_cost"] / item["consumed_lessons"] if item["consumed_lessons"] > 0 else item["unit_prices"][-1]
            item["unit_price"] = unit_price
            if paid_net > 0 and unit_price > 0:
                purchased = paid_net / unit_price
                remaining = purchased - item["consumed_lessons"]
                item["estimated_purchased_lessons"] = purchased
                item["estimated_remaining_lessons"] = remaining
                campus_item["estimated_purchased_lessons"] += purchased
                campus_item["consumed_lessons"] += item["consumed_lessons"]
                campus_item["estimated_remaining_lessons"] += remaining
                if remaining < 0:
                    campus_item["negative_count"] += 1
                elif remaining <= 3:
                    campus_item["low_count"] += 1
                details.append({
                    "campus": campus,
                    "student_name": item["student_name"],
                    "business_no": item["business_no"],
                    "paid_net": round(paid_net, 2),
                    "unit_price": round(unit_price, 2),
                    "estimated_purchased_lessons": round(purchased, 1),
                    "consumed_lessons": round(item["consumed_lessons"], 1),
                    "estimated_remaining_lessons": round(remaining, 1),
                    "status": "negative" if remaining < 0 else ("low" if remaining <= 3 else "ok"),
                })
            elif paid_net > 0:
                campus_item["unknown_order_amount"] += paid_net
                campus_item["projected_remaining_low"] += paid_net / high_price if high_price else 0
                campus_item["projected_remaining_mid"] += paid_net / mid_price if mid_price else 0
                campus_item["projected_remaining_high"] += paid_net / low_price if low_price else 0
                unknown_orders.append({
                    "campus": campus,
                    "student_name": item["student_name"],
                    "business_no": item["business_no"],
                    "paid_net": round(paid_net, 2),
                    "reason": "订单未匹配到课消单价，暂不能估算课时",
                })

        campus_rows = []
        for item in campus_summary.values():
            row = dict(item)
            row["student_count"] = len(row["student_count"])
            for key in (
                "estimated_purchased_lessons", "consumed_lessons", "ledger_consumed_lessons",
                "estimated_remaining_lessons", "paid_net", "unknown_order_amount",
                "projected_remaining_low", "projected_remaining_mid", "projected_remaining_high",
            ):
                row[key] = round(row[key], 1)
            row["total_remaining_low"] = round(row["estimated_remaining_lessons"] + row["projected_remaining_low"], 1)
            row["total_remaining_mid"] = round(row["estimated_remaining_lessons"] + row["projected_remaining_mid"], 1)
            row["total_remaining_high"] = round(row["estimated_remaining_lessons"] + row["projected_remaining_high"], 1)
            campus_rows.append(row)
        details.sort(key=lambda x: (x["estimated_remaining_lessons"], -x["consumed_lessons"]))
        totals = {
            "estimated_purchased_lessons": round(sum(r["estimated_purchased_lessons"] for r in campus_rows), 1),
            "consumed_lessons": round(sum(r["consumed_lessons"] for r in campus_rows), 1),
            "ledger_consumed_lessons": round(sum(r["ledger_consumed_lessons"] for r in campus_rows), 1),
            "estimated_remaining_lessons": round(sum(r["estimated_remaining_lessons"] for r in campus_rows), 1),
            "unknown_order_amount": round(sum(r["unknown_order_amount"] for r in campus_rows), 1),
            "projected_remaining_low": round(sum(r["projected_remaining_low"] for r in campus_rows), 1),
            "projected_remaining_mid": round(sum(r["projected_remaining_mid"] for r in campus_rows), 1),
            "projected_remaining_high": round(sum(r["projected_remaining_high"] for r in campus_rows), 1),
            "total_remaining_low": round(sum(r["total_remaining_low"] for r in campus_rows), 1),
            "total_remaining_mid": round(sum(r["total_remaining_mid"] for r in campus_rows), 1),
            "total_remaining_high": round(sum(r["total_remaining_high"] for r in campus_rows), 1),
            "paid_net": round(sum(r["paid_net"] for r in campus_rows), 1),
            "negative_count": sum(r["negative_count"] for r in campus_rows),
            "low_count": sum(r["low_count"] for r in campus_rows),
        }
        imported_campus = []
        daily_deduction_by_campus = {}
        for report_row in daily_rows:
            try:
                report = json.loads(report_row["payload_json"] or "{}")
            except Exception:
                continue
            campus = normalize_campus_name(report.get("campus"), aliases) or "未分配"
            item = daily_deduction_by_campus.setdefault(campus, {
                "daily_deduct_hours": 0.0,
                "daily_deduct_amount": 0.0,
                "daily_deduct_students": 0.0,
                "daily_report_count": 0,
                "first_deduct_date": report_row["date"] or "",
                "last_deduct_date": report_row["date"] or "",
            })
            item["daily_deduct_hours"] += float(report.get("consume_hours") or 0)
            item["daily_deduct_amount"] += float(report.get("consume_amt") or 0)
            item["daily_deduct_students"] += float(report.get("consume_num") or 0)
            item["daily_report_count"] += 1
            if report_row["date"] and (not item["first_deduct_date"] or report_row["date"] < item["first_deduct_date"]):
                item["first_deduct_date"] = report_row["date"]
            if report_row["date"] and report_row["date"] > item["last_deduct_date"]:
                item["last_deduct_date"] = report_row["date"]
        imported_totals = {
            "rows_count": 0,
            "student_count": 0,
            "purchased_qty": 0.0,
            "gifted_qty": 0.0,
            "consumed_qty": 0.0,
            "transferred_qty": 0.0,
            "remaining_qty": 0.0,
            "remaining_amount": 0.0,
            "daily_deduct_hours": 0.0,
            "daily_deduct_amount": 0.0,
            "daily_deduct_students": 0.0,
            "daily_report_count": 0,
            "net_remaining_qty": 0.0,
            "net_remaining_amount": 0.0,
            "deduction_start_date": baseline_date,
            "imported_at": "",
            "unique_student_count": int(imported_unique_total or 0),
        }
        for row in imported_rows:
            deduction = daily_deduction_by_campus.get(row["campus"], {})
            daily_deduct_hours = round(float(deduction.get("daily_deduct_hours") or 0), 1)
            daily_deduct_amount = round(float(deduction.get("daily_deduct_amount") or 0), 2)
            remaining_qty = round(float(row["remaining_qty"] or 0), 1)
            remaining_amount = round(float(row["remaining_amount"] or 0), 2)
            item = {
                "campus": row["campus"],
                "rows_count": int(row["rows_count"] or 0),
                "student_count": int(row["student_count"] or 0),
                "purchased_qty": round(float(row["purchased_qty"] or 0), 1),
                "gifted_qty": round(float(row["gifted_qty"] or 0), 1),
                "consumed_qty": round(float(row["consumed_qty"] or 0), 1),
                "transferred_qty": round(float(row["transferred_qty"] or 0), 1),
                "remaining_qty": remaining_qty,
                "remaining_amount": remaining_amount,
                "daily_deduct_hours": daily_deduct_hours,
                "daily_deduct_amount": daily_deduct_amount,
                "daily_deduct_students": round(float(deduction.get("daily_deduct_students") or 0), 1),
                "daily_report_count": int(deduction.get("daily_report_count") or 0),
                "net_remaining_qty": round(remaining_qty - daily_deduct_hours, 1),
                "net_remaining_amount": round(remaining_amount - daily_deduct_amount, 2),
                "first_deduct_date": deduction.get("first_deduct_date", ""),
                "last_deduct_date": deduction.get("last_deduct_date", ""),
                "imported_at": row["imported_at"] or "",
                "import_batch": row["import_batch"] or "",
            }
            for key in ("rows_count", "student_count"):
                imported_totals[key] += item[key]
            for key in ("purchased_qty", "gifted_qty", "consumed_qty", "transferred_qty", "remaining_qty", "remaining_amount"):
                imported_totals[key] += item[key]
            for key in ("daily_deduct_hours", "daily_deduct_amount", "daily_deduct_students", "daily_report_count", "net_remaining_qty", "net_remaining_amount"):
                imported_totals[key] += item[key]
            if item["imported_at"] > imported_totals["imported_at"]:
                imported_totals["imported_at"] = item["imported_at"]
            imported_campus.append(item)
        for key in ("purchased_qty", "gifted_qty", "consumed_qty", "transferred_qty", "remaining_qty", "daily_deduct_hours", "daily_deduct_students", "net_remaining_qty"):
            imported_totals[key] = round(imported_totals[key], 1)
        for key in ("remaining_amount", "daily_deduct_amount", "net_remaining_amount"):
            imported_totals[key] = round(imported_totals[key], 2)
        return {
            "basis": "库存为经营估算口径，不是小麦官方余额。已匹配订单按实际课消单价折算；未匹配订单按已同步课消单价的低/中/高档折算为库存区间；历史赠课和未录入引流课包后续进入人工补充项。",
            "price_model": price_model,
            "totals": totals,
            "imported_inventory": {
                "basis": "来自小麦导出的报读课程表：剩余数量=购买数量+赠送数量-消耗数量+退转数量；库存金额=剩余课消金额。核算库存=导入剩余-最近导入日之后的日报消课，不写回小麦。",
                "totals": imported_totals,
                "by_campus": sorted(imported_campus, key=lambda x: x["net_remaining_qty"], reverse=True),
            },
            "by_campus": sorted(campus_rows, key=lambda x: x["estimated_remaining_lessons"], reverse=True),
            "risk_details": details[:80],
            "unknown_orders": unknown_orders[:80],
        }

    def dashboard(self, date):
        reports = self.list_reports(date)
        campus_names = self.get_runtime_campus_names()
        revenue = {
            "total": 0,
            "by_campus": {},
            "by_role": {
                "校长官方营收": 0,
                "顾问新签续费": 0,
                "教练新签": 0,
            },
        }
        consume = {
            "total": 0,
            "total_students": 0,
            "total_hours": 0,
            "by_campus": {},
        }

        for campus in campus_names:
            revenue["by_campus"][campus] = {
                "total": 0,
                "official": 0,
                "consultSales": 0,
                "coachSales": 0,
            }
            consume["by_campus"][campus] = {
                "amount": 0,
                "students": 0,
                "hours": 0,
            }

        for report in reports:
            campus = normalize_campus_name(report.get("campus"), self.get_runtime_aliases())
            revenue["by_campus"].setdefault(campus, {
                "total": 0,
                "official": 0,
                "consultSales": 0,
                "coachSales": 0,
            })
            consume["by_campus"].setdefault(campus, {
                "amount": 0,
                "students": 0,
                "hours": 0,
            })

            if report.get("type") == "principal":
                official = report.get("revenue", 0) or 0
                revenue["total"] += official
                revenue["by_role"]["校长官方营收"] += official
                revenue["by_campus"][campus]["total"] += official
                revenue["by_campus"][campus]["official"] += official
            elif report.get("type") == "consult":
                sales = (report.get("new_amt", 0) or 0) + (report.get("renew_amt", 0) or 0)
                revenue["by_role"]["顾问新签续费"] += sales
                revenue["by_campus"][campus]["consultSales"] += sales
            elif report.get("type") == "coach":
                coach_sales = report.get("new_sign", 0) or 0
                amount = report.get("consume_amt", 0) or 0
                students = report.get("consume_num", 0) or 0
                hours = report.get("consume_hours", 0) or 0
                revenue["by_role"]["教练新签"] += coach_sales
                revenue["by_campus"][campus]["coachSales"] += coach_sales
                consume["total"] += amount
                consume["total_students"] += students
                consume["total_hours"] += hours
                consume["by_campus"][campus]["amount"] += amount
                consume["by_campus"][campus]["students"] += students
                consume["by_campus"][campus]["hours"] += hours

        return {
            "success": True,
            "date": date,
            "last_update": now_text(),
            "reports_count": len(reports),
            "revenue": revenue,
            "consume": consume,
            "quality": self.data_quality(date),
        }


def validate_report(data, campuses):
    if not isinstance(data, dict):
        return "提交内容必须是JSON对象"
    date = data.get("date") or datetime.now().strftime("%Y-%m-%d")
    data["date"] = date
    if len(date) != 10 or date[4] != "-" or date[7] != "-":
        return "日期格式必须是YYYY-MM-DD"
    try:
        report_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        return "日期格式必须是YYYY-MM-DD"
    max_date = (datetime.now() + timedelta(days=1)).date()
    if report_date < REPORT_DATE_MIN or report_date > max_date:
        return f"日期超出允许范围（{REPORT_DATE_MIN.isoformat()} 至 {max_date.isoformat()}）"
    if data.get("type") not in {"principal", "coach", "consult"}:
        return "type必须是principal/coach/consult"
    if not data.get("name"):
        return "name不能为空"
    if not data.get("campus"):
        return "campus不能为空"
    aliases = {}
    try:
        from lib.runtime_truth import load_campus_aliases
        aliases = load_campus_aliases()
    except Exception:
        aliases = AppHandler.cfg.get("campus_aliases", {}) if AppHandler.cfg else {}
    data["campus"] = normalize_campus_name(data.get("campus"), aliases)
    campus_names = {c["name"] for c in campuses}
    if campus_names and data.get("campus") not in campus_names:
        return f"未知校区: {data.get('campus')}"
    for field in NUMERIC_FIELDS:
        if field in data and data[field] not in ("", None):
            try:
                num = float(data[field])
            except (TypeError, ValueError):
                return f"{field}必须是数字"
            if num < 0:
                return f"{field}不能为负数"
            max_value = NUMERIC_FIELD_LIMITS.get(field)
            if max_value is not None and num > max_value:
                return f"{field}超出允许范围（最大 {int(max_value)}）"
    try:
        import os as _os_q, sys as _sys_q
        _tq = _os_q.path.join(_os_q.path.dirname(_os_q.path.abspath(__file__)), "tools")
        if _tq not in _sys_q.path:
            _sys_q.path.insert(0, _tq)
        from report_content_validate import validate_report_content
        _qerr = validate_report_content(data)
        if _qerr:
            return _qerr
    except Exception as _qe:
        return f"内容校验异常: {_qe}"
    return ""


def load_runtime_webhooks(required=True):
    from lib.push_webhooks import PushWebhookConfigError, load_daily_push_webhooks
    try:
        return load_daily_push_webhooks(required=required)
    except PushWebhookConfigError:
        if required:
            raise
        return "", ""


class AppHandler(BaseHTTPRequestHandler):
    store = None
    cfg = None

    def log_message(self, fmt, *args):
        print(f"[{now_text()}] {self.address_string()} {fmt % args}")

    def send_headers(self, status=200, content_type="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()

    def send_json(self, data, status=200):
        self.send_headers(status)
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))


    def load_roster_data(self):
        return self.store.get_roster_config()

    def _client_ip(self):
        ip = self.client_address[0] if self.client_address else ""
        forwarded = (self.headers.get("X-Real-IP") or "").strip()
        if forwarded:
            return forwarded
        return ip

    def _internal_token_ok(self):
        ip = self._client_ip()
        if ip not in ("127.0.0.1", "::1"):
            return False
        try:
            from utils.internal_auth import load_internal_token
            expected = load_internal_token()
        except Exception:
            return False
        if not expected:
            return False
        return self.headers.get("Authorization", "") == f"Bearer {expected}"

    def token_ok(self):
        if self.wecom_session():
            return True
        if self._internal_token_ok():
            return True
        return False

    def wecom_session(self):
        try:
            from routes.wecom_auth import (
                _load_wecom,
                _session_secret,
                _verify_session,
                SESSION_COOKIE,
                revalidate_session,
            )
            cfg = _load_wecom() or {}
            cookie = self.headers.get("Cookie") or ""
            token = ""
            for part in cookie.split(";"):
                part = part.strip()
                if part.startswith(SESSION_COOKIE + "="):
                    token = urllib.parse.unquote(part.split("=", 1)[1])
                    break
            session = _verify_session(token, _session_secret(cfg))
            return revalidate_session(session)
        except Exception:
            return None

    def role_ok(self, required_role):
        if not required_role:
            return True
        # 本机内部令牌（smoke_test / cron 等可信服务端调用）视为已授权
        if self._internal_token_ok():
            return True
        session = self.wecom_session()
        if required_role == "platform_console":
            return bool(session and session.get("platform_console"))
        return False

    def send_forbidden(self, required_role):
        session = self.wecom_session() or {}
        try:
            meta = self.request_meta()
            meta["actor_source"] = "wecom_session" if session else meta.get("actor_source", "public_or_unknown")
            meta["actor"] = {
                "name": (session.get("name") or ""),
                "role": required_role or "",
            }
            meta.setdefault("meta", {})
            meta["meta"]["required_role"] = required_role
            self.store.audit(
                "forbidden_management_action",
                {
                    "resource_type": "api",
                    "resource_id": urlparse(self.path).path,
                },
                success=False,
                error=f"required_role:{required_role}",
                request_meta=meta,
            )
        except Exception:
            pass
        self.send_json({
            "success": False,
            "error": "需要企微总部管理权限",
            "required_role": required_role,
        }, 403)

    def request_meta(self):
        auth = self.headers.get("Authorization", "")
        try:
            from utils.internal_auth import load_internal_token
            expected = load_internal_token()
        except Exception:
            expected = ""
        bearer_ok = bool(expected and auth == f"Bearer {expected}" and self._client_ip() in ("127.0.0.1", "::1"))
        return {
            "ip": self.client_address[0] if self.client_address else "",
            "user_agent": self.headers.get("User-Agent", ""),
            "actor_source": "internal_token" if bearer_ok else ("wecom_session" if self.wecom_session() else "public_or_unknown"),
            "meta": {
                "method": self.command,
                "path": urlparse(self.path).path,
                "bearer_present": bearer_ok,
            },
        }

    def public_static_ok(self, path):
        if path.startswith("/html/"):
            path = path[5:]
        if path == "/":
            path = "/console.html"
        return path in PUBLIC_STATIC_PATHS

    def do_OPTIONS(self):
        self.send_headers()

    def do_HEAD(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/favicon.ico":
            self.send_headers(204, "image/x-icon")
            return
        if path in {"/health", "/health/deep"}:
            self.send_headers()
            return
        if path.startswith("/html/"):
            path = path[5:]
        if path == "/":
            path = "/console.html"
        file_path = Path(self.cfg["html_dir"]) / path.lstrip("/")
        try:
            resolved = file_path.resolve()
            if not str(resolved).startswith(str(Path(self.cfg["html_dir"]).resolve())):
                raise FileNotFoundError
            if not resolved.is_file():
                raise FileNotFoundError
            content_type = {
                ".html": "text/html; charset=utf-8",
                ".js": "application/javascript; charset=utf-8",
                ".css": "text/css; charset=utf-8",
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".gif": "image/gif",
                ".txt": "text/plain; charset=utf-8",
            }.get(resolved.suffix.lower(), "application/octet-stream")
            self.send_headers(200, content_type)
        except FileNotFoundError:
            self.send_headers(404)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/favicon.ico":
            self.send_headers(204, "image/x-icon")
            return
        if path == "/health":
            self.send_json({"success": True, "status": "healthy", "version": "v2", "tenant": current_tenant(self.cfg)})
            return
        if path == "/health/deep":
            checks = {}
            details = {}
            db_path = Path(self.cfg["db_path"])
            today = datetime.now().strftime("%Y-%m-%d")
            required_tables = {
                "reports", "push_state", "audit_logs", "campuses",
                "campus_aliases", "staff_members", "campus_targets", "personal_targets",
                "staff_change_log",
                "data_quality_issues", "xiaomai_sync_runs", "xiaomai_students",
                "xiaomai_classes", "xiaomai_courses", "xiaomai_roll_calls",
                "xiaomai_hour_costs", "xiaomai_trades",
            }
            required_pages = [
                "summary.html", "coach.html", "consult.html", "principal.html",
                "coach_feishu.html", "principal_feishu.html", "consult_feishu.html",
                "xiaomai_dashboard.html",
            ]

            try:
                with self.store.connect() as conn:
                    conn.execute("SELECT 1").fetchone()
                    tables = {
                        row["name"]
                        for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                    }
                    report_count = conn.execute("SELECT COUNT(*) AS c FROM reports WHERE tenant_id=?", (self.store.tid,)).fetchone()["c"]
                    integrity = conn.execute("PRAGMA quick_check").fetchone()[0]
                details["database"] = {
                    "path": str(db_path),
                    "size_bytes": db_path.stat().st_size if db_path.exists() else 0,
                    "wal_exists": db_path.with_suffix(db_path.suffix + "-wal").exists(),
                    "report_count": report_count,
                    "tables": sorted(tables),
                    "integrity": integrity,
                }
                checks["database"] = integrity == "ok" and required_tables.issubset(tables)
            except Exception as e:
                checks["database"] = False
                details["database_error"] = str(e)

            for key in ("data_dir", "backup_dir", "audit_dir", "html_dir"):
                path_obj = Path(self.cfg[key])
                checks[key] = path_obj.exists() and os.access(path_obj, os.W_OK)
                details[key] = str(path_obj)

            usage = shutil.disk_usage(self.cfg["data_dir"])
            disk_free_percent = round(usage.free / usage.total * 100, 2)
            details["disk"] = {
                "total_bytes": usage.total,
                "free_bytes": usage.free,
                "free_percent": disk_free_percent,
            }
            checks["disk_free"] = disk_free_percent > 15

            backup_file = Path(self.cfg["backup_dir"]) / f"{today}.json"
            latest_backups = sorted(Path(self.cfg["backup_dir"]).glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
            latest_backup = latest_backups[0] if latest_backups else None
            checks["backup_recent"] = bool(latest_backup and time.time() - latest_backup.stat().st_mtime < 36 * 3600)
            details["backup"] = {
                "today_exists": backup_file.exists(),
                "latest": str(latest_backup) if latest_backup else "",
                "latest_age_seconds": int(time.time() - latest_backup.stat().st_mtime) if latest_backup else None,
                "latest_size_bytes": latest_backup.stat().st_size if latest_backup else 0,
            }

            system_backup_root = Path(self.cfg.get("base_dir", ".")) / "system_backups"
            system_backups = sorted(
                [p for p in system_backup_root.glob("*") if p.is_dir() and p.name != "latest"],
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            ) if system_backup_root.exists() else []
            latest_system_backup = system_backups[0] if system_backups else None
            checks["system_backup_recent"] = bool(
                latest_system_backup and time.time() - latest_system_backup.stat().st_mtime < 36 * 3600
            )
            details["system_backup"] = {
                "root": str(system_backup_root),
                "latest": str(latest_system_backup) if latest_system_backup else "",
                "latest_age_seconds": int(time.time() - latest_system_backup.stat().st_mtime) if latest_system_backup else None,
                "latest_size_bytes": sum(f.stat().st_size for f in latest_system_backup.rglob("*") if f.is_file()) if latest_system_backup else 0,
            }

            missing_pages = [p for p in required_pages if not (Path(self.cfg["html_dir"]) / p).is_file()]
            checks["static_pages"] = not missing_pages
            details["static_pages"] = {"required": required_pages, "missing": missing_pages}

            audit_files = sorted(Path(self.cfg["audit_dir"]).glob("audit_*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
            checks["audit_writable"] = checks.get("audit_dir", False)
            details["audit"] = {
                "latest": str(audit_files[0]) if audit_files else "",
                "latest_size_bytes": audit_files[0].stat().st_size if audit_files else 0,
            }

            load_avg = os.getloadavg() if hasattr(os, "getloadavg") else (0, 0, 0)
            checks["load"] = load_avg[0] < (os.cpu_count() or 1) * 2
            details["load_average"] = [round(x, 2) for x in load_avg]

            ok = all(checks.values())
            self.send_json({
                "success": ok,
                "status": "healthy" if ok else "degraded",
                "checked_at": now_text(),
                "version": "v2",
                "checks": checks,
                "details": details,
            }, 200 if ok else 503)
            return
        if path == "/api/check-submitted":
            date = params.get("date", [""])[0]
            name = params.get("name", [""])[0]
            rtype = params.get("type", [""])[0]
            campus = params.get("campus", [""])[0]
            if not date or not name or not rtype:
                self.send_json({"submitted": False})
                return
            if campus:
                existing = self.store.get_existing(date, rtype, campus, name)
            else:
                reports = [r for r in self.store.list_reports(date) if r.get("name") == name and r.get("type") == rtype]
                existing = {"submitted_at": reports[-1].get("submitted_at", "")} if reports else None
            if existing:
                self.send_json({"submitted": True, "submitted_at": existing["submitted_at"]})
            else:
                self.send_json({"submitted": False})
            return

        # PUBLIC_READ: /api/roster GET 兼容期免鉴权（花名册只读，字段白名单）
        if path == "/api/roster":
            data = self.load_roster_data()
            if self.token_ok():
                self.send_json(data)
            else:
                self.send_json(filter_roster_public(data))
            return

        route = EXTRA_ROUTES.get(("GET", path))
        if route:
            if route["requires_token"] and not self.token_ok():
                self.send_json({"success": False, "error": "访问未授权"}, 401)
                return
            if not self.role_ok(route.get("required_role")):
                self.send_forbidden(route.get("required_role"))
                return
            try:
                route["func"](self, params)
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
            return

        if not self.public_static_ok(path) and not self.token_ok():
            self.send_json({"success": False, "error": "访问未授权"}, 401)
            return

        if path == "/api/reports":
            date = params.get("date", [""])[0]
            self.send_json({"reports": self.store.list_reports(date) if date else []})
            return
        if path == "/api/data-quality":
            date = params.get("date", [datetime.now().strftime("%Y-%m-%d")])[0]
            self.send_json(self.store.data_quality(date))
            return
        if path == "/api/quality/issues":
            date = params.get("date", [""])[0]
            status = params.get("status", ["open"])[0]
            limit = params.get("limit", ["200"])[0]
            try:
                self.send_json({
                    "success": True,
                    "issues": self.store.list_quality_issues(date=date, status=status, limit=limit),
                })
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, status=400)
            return
        if path == "/api/analytics":
            today = datetime.now().strftime("%Y-%m-%d")
            start = params.get("start", [today])[0]
            end = params.get("end", [today])[0]
            try:
                self.send_json({"success": True, "analytics": self.store.analytics_range(start, end)})
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 400)
            return
        if path == "/api/xiaomai/status":
            self.send_json(self.store.xiaomai_status())
            return
        if path == "/api/xiaomai/dashboard":
            date = params.get("date", [datetime.now().strftime("%Y-%m-%d")])[0]
            try:
                self.send_json(self.store.xiaomai_dashboard(date))
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
            return
        if path == "/api/xiaomai/students":
            try:
                self.send_json(self.store.xiaomai_students_profile(
                    campus=params.get("campus", [""])[0],
                    status=params.get("status", [""])[0],
                    q=params.get("q", [""])[0],
                    limit=params.get("limit", ["300"])[0],
                    page=params.get("page", ["1"])[0],
                ))
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
            return
        if path == "/api/ops/health-summary":
            try:
                quality = self.store.data_quality(params.get("date", [datetime.now().strftime("%Y-%m-%d")])[0])
                with self.store.connect() as conn:
                    report_count = conn.execute("SELECT COUNT(*) AS c FROM reports WHERE tenant_id=?", (self.store.tid,)).fetchone()["c"]
                    audit_count = conn.execute("SELECT COUNT(*) AS c FROM audit_logs WHERE tenant_id=?", (self.store.tid,)).fetchone()["c"]
                    open_issues = conn.execute("SELECT COUNT(*) AS c FROM data_quality_issues WHERE status='open' AND tenant_id=?", (self.store.tid,)).fetchone()["c"]
                usage = shutil.disk_usage(self.cfg["data_dir"])
                latest_backup = None
                backups = sorted(Path(self.cfg["backup_dir"]).glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
                if backups:
                    latest_backup = backups[0]
                self.send_json({
                    "success": True,
                    "checked_at": now_text(),
                    "database": {"reports": report_count, "audit_logs": audit_count, "open_issues": open_issues},
                    "quality": quality,
                    "disk": {"free_percent": round(usage.free / usage.total * 100, 2), "free_bytes": usage.free},
                    "backup": {
                        "latest": str(latest_backup) if latest_backup else "",
                        "latest_age_seconds": int(time.time() - latest_backup.stat().st_mtime) if latest_backup else None,
                    },
                })
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
            return
        if path == "/api/audit-logs":
            limit = params.get("limit", ["100"])[0]
            date = params.get("date", [""])[0]
            action = params.get("action", [""])[0]
            campus = params.get("campus", [""])[0]
            name = params.get("name", [""])[0]
            self.send_json({
                "success": True,
                "logs": self.store.list_audit_logs(limit=limit, date=date, action=action, campus=campus, name=name),
            })
            return
        if path == "/api/admin/config":
            if not self.role_ok("platform_console"):
                self.send_forbidden("platform_console")
                return
            self.send_json({"success": True, "config": self.store.get_admin_config()})
            return

        if path == "/api/staff/change-log":
            month = params.get("month", [""])[0]
            name = params.get("name", [""])[0]
            limit = params.get("limit", ["100"])[0]
            self.send_json({
                "success": True,
                "items": self.store.list_staff_changes(effective_month=month, name=name, limit=limit),
            })
            return
        if path == "/api/goals":
            goals = self.store.get_goals_config(params.get("target_month", [""])[0])
            self.send_json(goals)
            return
        if path == "/api/dashboard":
            date = params.get("date", [datetime.now().strftime("%Y-%m-%d")])[0]
            self.send_json(self.store.dashboard(date))
            return
        if path == "/api/refresh":
            self.send_json({"success": True, "refreshed_at": now_text()})
            return

        self.serve_static(path)

    def serve_static(self, path):
        if path.startswith("/html/"):
            path = path[5:]
        if path == "/":
            path = "/console.html"
        file_path = Path(self.cfg["html_dir"]) / path.lstrip("/")
        try:
            resolved = file_path.resolve()
            if not str(resolved).startswith(str(Path(self.cfg["html_dir"]).resolve())):
                raise FileNotFoundError
            if not resolved.is_file():
                raise FileNotFoundError
            content_type = {
                ".html": "text/html; charset=utf-8",
                ".js": "application/javascript; charset=utf-8",
                ".css": "text/css; charset=utf-8",
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".gif": "image/gif",
                ".txt": "text/plain; charset=utf-8",
            }.get(resolved.suffix.lower(), "application/octet-stream")
            self.send_headers(200, content_type)
            with open(resolved, "rb") as f:
                self.wfile.write(f.read())
        except FileNotFoundError:
            self.send_json({"success": False, "error": "File not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/submit":
            meta = self.request_meta()
            try:
                data = self.read_json()
                from routes.wecom_auth import require_wecom_or_internal, assert_staff_self
                if not require_wecom_or_internal(self):
                    return
                if not self._internal_token_ok():
                    if not assert_staff_self(
                        self,
                        data.get("name"),
                        campus=data.get("campus"),
                        error_message="只能提交本人日报",
                    ):
                        return
                err = validate_report(data, self.store.get_runtime_campuses_for_validate())
                if err:
                    self.store.audit(
                        "submit_validation_failed",
                        {
                            "date": data.get("date", ""),
                            "type": data.get("type", ""),
                            "campus": data.get("campus", ""),
                            "name": data.get("name", ""),
                            "resource_type": "report",
                        },
                        after=data,
                        success=False,
                        error=err,
                        request_meta=meta,
                    )
                    self.send_json({"success": False, "error": err}, 400)
                    return
                approved_existing, existing_row, before_payload = self.store.existing_report_is_approved(
                    data.get("date", ""),
                    data.get("type", ""),
                    data.get("campus", ""),
                    data.get("name", ""),
                )
                if approved_existing:
                    self.store.audit(
                        "submit_rejected_approved_duplicate",
                        {
                            "date": data.get("date", ""),
                            "type": data.get("type", ""),
                            "campus": data.get("campus", ""),
                            "name": data.get("name", ""),
                            "resource_type": "report",
                        },
                        before=before_payload,
                        after=data,
                        success=False,
                        error="approved_report_locked",
                        request_meta=meta,
                    )
                    self.send_json({
                        "success": False,
                        "error": "该日报已审核，不能重复提报或覆盖",
                        "already_approved": True,
                        "submitted_at": existing_row["submitted_at"] if existing_row else "",
                    }, 409)
                    return
                result = self.store.upsert_report(data, force=bool(data.get("force")), source="submit", request_meta=meta)
                if result.get("success") and not data.get("skip_wecom_push"):
                    try:
                        import sys as _sys
                        _tools = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools")
                        if _tools not in _sys.path:
                            _sys.path.insert(0, _tools)
                        from report_wecom_text import format_report_wecom_text
                        _text = format_report_wecom_text(data)
                        wechat_url, _ = load_runtime_webhooks(required=True)
                        _push = send_webhook(wechat_url, {"text": _text}, "wecom")
                        result["wecom_pushed"] = bool(_push.get("success"))
                        if not _push.get("success"):
                            result["wecom_error"] = _push.get("error") or str(_push.get("response", ""))
                    except Exception as _e:
                        result["wecom_pushed"] = False
                        result["wecom_error"] = str(_e)
                if result.get("success"):
                    try:
                        from routes.principal_backfill import auto_resolve_after_report
                        auto_resolve_after_report(data.get("date",""), data.get("campus",""), data.get("role",""), data)
                    except Exception as exc:
                        import logging
                        logging.getLogger("jingrui.daily").warning("auto_resolve failed: %s", exc)
                self.send_json(result)
            except Exception as e:
                try:
                    self.store.audit(
                        "submit_error",
                        {"resource_type": "report"},
                        success=False,
                        error=str(e),
                        request_meta=meta,
                    )
                except Exception:
                    pass
                self.send_json({"success": False, "error": f"提交失败: {e}"}, 500)
            return

        route = EXTRA_ROUTES.get(("POST", path))
        if route:
            if route["requires_token"] and not self.token_ok():
                self.send_json({"success": False, "error": "访问未授权"}, 401)
                return
            if not self.role_ok(route.get("required_role")):
                self.send_forbidden(route.get("required_role"))
                return
            try:
                body = None if route.get("raw_body") else self.read_json()
                route["func"](self, body)
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
            return

        if not self.token_ok():
            try:
                self.store.audit(
                    "unauthorized_post",
                    {"resource_type": "api", "resource_id": path},
                    success=False,
                    error="unauthorized",
                    request_meta=self.request_meta(),
                )
            except Exception:
                pass
            self.send_json({"success": False, "error": "访问未授权"}, 401)
            return
        if path == "/api/send-wecom":
            body = self.read_json()
            wechat_url, _ = load_runtime_webhooks(required=True)
            result = send_webhook(wechat_url, body, "wecom")
            self.store.audit(
                "send_wecom",
                {"resource_type": "webhook", "resource_id": "wecom"},
                after={"text_length": len(body.get("text", ""))},
                success=bool(result.get("success")),
                error=result.get("error", ""),
                request_meta=self.request_meta(),
            )
            self.send_json(result)
            return
        if path == "/api/send-feishu":
            body = self.read_json()
            _, feishu_url = load_runtime_webhooks(required=True)
            result = send_webhook(feishu_url, body, "feishu")
            self.store.audit(
                "send_feishu",
                {"resource_type": "webhook", "resource_id": "feishu"},
                after={"text_length": len(body.get("text", ""))},
                success=bool(result.get("success")),
                error=result.get("error", ""),
                request_meta=self.request_meta(),
            )
            self.send_json(result)
            return
        if path == "/api/quality/scan":
            if not self.role_ok("platform_console"):
                self.send_forbidden("platform_console")
                return
            try:
                body = self.read_json()
                date = body.get("date") or datetime.now().strftime("%Y-%m-%d")
                issues = self.store.persist_quality_issues(date)
                self.store.audit(
                    "quality_scan",
                    {"resource_type": "data_quality", "resource_id": date, "date": date},
                    after={"issues_count": len(issues)},
                    request_meta=self.request_meta(),
                )
                self.send_json({"success": True, "date": date, "issues_count": len(issues), "issues": issues})
            except Exception as e:
                self.send_json({"success": False, "error": str(e)}, 500)
            return
        if path == "/api/admin/config":
            if not self.role_ok("platform_console"):
                self.send_forbidden("platform_console")
                return
            try:
                data = self.read_json()
                saved = self.store.save_admin_config(data.get("config", data), request_meta=self.request_meta())
                self.send_json({"success": True, "config": saved})
            except Exception as e:
                try:
                    self.store.audit(
                        "config_update_failed",
                        {"resource_type": "config", "resource_id": "admin_config"},
                        after=data if "data" in locals() else {},
                        success=False,
                        error=str(e),
                        request_meta=self.request_meta(),
                    )
                except Exception:
                    pass
                self.send_json({"success": False, "error": str(e)}, 500)
            return

        self.send_json({"success": False, "error": "API not found"}, 404)


def load_goals(path):
    if not path or not os.path.exists(path):
        return {"target_month": "", "campus_targets": {}, "personal_goals": {}}
    try:
        import yaml
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        personal = {}
        for p in cfg.get("person_targets", []):
            personal.setdefault(p.get("campus", ""), {})[p.get("name", "")] = {
                "consume": p.get("consume_target", 0),
                "newRevenue": p.get("revenue_target", 0),
                "visitCount": p.get("visit_count_target", 0),
            }
        return {
            "target_month": cfg.get("target_month", ""),
            "campus_targets": cfg.get("campus_targets", {}),
            "personal_goals": personal,
        }
    except Exception as e:
        return {"target_month": "", "campus_targets": {}, "personal_goals": {}, "error": str(e)}


def send_webhook(url, body, channel):
    if not url:
        return {"success": False, "error": f"{channel} webhook未配置"}
    text = body.get("text", "")
    if channel == "wecom":
        payload = {"msgtype": "markdown", "markdown": {"content": text}}
    else:
        payload = {
            "msg_type": "interactive",
            "card": {
                "config": {"wide_screen_mode": True},
                "header": {"title": {"tag": "plain_text", "content": "鲸锐体育日报通知"}, "template": "blue"},
                "elements": [{"tag": "div", "text": {"tag": "lark_md", "content": text}}],
            },
        }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        ok = result.get("errcode", result.get("code", 0)) == 0
        return {"success": ok, "response": result}
    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.json")
    args = parser.parse_args()
    cfg = load_config(args.config)
    AppHandler.cfg = cfg
    AppHandler.store = Store(cfg)

    try:
        import sys
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        import routes  # noqa: F401  -- side-effect: registers EXTRA_ROUTES
        if EXTRA_ROUTES:
            print(f"Loaded {len(EXTRA_ROUTES)} extra route(s): {sorted(EXTRA_ROUTES.keys())}", flush=True)
        else:
            print("routes/ imported but EXTRA_ROUTES is empty", flush=True)
    except Exception as e:
        print(f"WARN: failed to load routes/: {e}", flush=True)

    server = ThreadingHTTPServer((cfg["host"], int(cfg["port"])), AppHandler)
    print(f"Jingrui Daily v2 listening on {cfg['host']}:{cfg['port']}")
    server.serve_forever()


if __name__ == "__main__":
    main()

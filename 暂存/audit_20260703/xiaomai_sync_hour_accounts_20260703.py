#!/usr/bin/env python3
import argparse
import base64
import hashlib
import json
import os
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15


BASE_DIR = Path(os.environ.get("JINGRUI_DAILY_BASE", "/opt/jingrui-daily-v2"))
CONFIG_PATH = Path(os.environ.get("XIAOMAI_CONFIG", str(BASE_DIR / "secure" / "xiaomaiapi_config.json")))
DAILY_CONFIG_PATH = Path(os.environ.get("DAILY_CONFIG", str(BASE_DIR / "config.json")))
WRITE_METHODS = {
    "open.editStudent", "open.saveSaleStudent", "open.signup", "open.payTradeVoucher",
    "open.cancelTradeVoucher", "open.discardTradeVoucher",
}


def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ms_to_date(value):
    try:
        return datetime.fromtimestamp(int(value) / 1000).strftime("%Y-%m-%d")
    except Exception:
        return ""


def stable_id(prefix, record, fields):
    for field in fields:
        if record.get(field):
            return str(record[field])
    raw = "|".join(str(record.get(f, "")) for f in fields) + json.dumps(record, ensure_ascii=False, sort_keys=True)
    return f"{prefix}_{hashlib.sha1(raw.encode('utf-8')).hexdigest()}"


def load_daily_db_path():
    with open(DAILY_CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    base = Path(cfg.get("base_dir", str(BASE_DIR))).resolve()
    data_dir = Path(cfg.get("data_dir", str(base / "data")))
    return Path(cfg.get("db_path", str(data_dir / "reports.sqlite3")))


def load_campus_aliases():
    try:
        with open(DAILY_CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {}
    aliases = dict(cfg.get("campus_aliases") or {})
    for item in cfg.get("campuses") or []:
        name = item.get("name", "")
        if name.endswith("校区"):
            aliases.setdefault(name[:-2], name)
    aliases.setdefault("12小", "十二小校区")
    aliases.setdefault("12小校区", "十二小校区")
    aliases.setdefault("17小", "中海环宇校区")
    aliases.setdefault("17小校区", "中海环宇校区")
    return aliases


def normalize_campus(campus, aliases):
    return aliases.get(campus, campus)


class XiaomaiClient:
    def __init__(self, config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            self.cfg = json.load(f)
        self.api_url = self.cfg["api_url"]
        self.app_id = self.cfg["app_id"]
        self.private_key = RSA.import_key(self.cfg["private_key"].replace("\\n", "\n"))
        self.tenant_id = self.cfg.get("tenant_id", "")
        self.timeout = int(self.cfg.get("request_timeout", 30) or 30)
        self.campuses = self.cfg.get("campuses") or {}

    def sign(self, params):
        pairs = []
        for key in sorted(params):
            if key == "sign" or params[key] is None:
                continue
            val = params[key]
            if isinstance(val, (dict, list)):
                val = json.dumps(val, ensure_ascii=False)
            pairs.append(f"{key}={val}")
        digest = SHA256.new("&".join(pairs).encode("utf-8"))
        return base64.b64encode(pkcs1_15.new(self.private_key).sign(digest)).decode("utf-8")

    def call(self, method, biz_content):
        if method in WRITE_METHODS:
            raise ValueError(f"write method blocked: {method}")
        params = {
            "app_id": self.app_id,
            "method": method,
            "format": "json",
            "charset": "UTF-8",
            "sign_type": "RSA2",
            "timestamp": str(int(time.time())),
            "version": "",
            "biz_content": json.dumps(biz_content, ensure_ascii=False),
        }
        if self.tenant_id:
            params["tenant_id"] = self.tenant_id
        params["sign"] = self.sign(params)
        resp = requests.post(self.api_url, json=params, headers={"Content-Type": "application/json"}, timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()
        wrapped = data.get("response", data)
        if str(wrapped.get("code")) != "10000":
            raise RuntimeError(f"{method} gateway error {wrapped.get('code')}: {wrapped.get('msg')}")
        result = wrapped.get("result") or {}
        if isinstance(result, dict) and str(result.get("code")) not in {"", "200"}:
            raise RuntimeError(f"{method} business error {result.get('code')}: {result.get('message')}")
        return result.get("result", result)

    def page(self, method, inst_id, extra=None, size=50, max_pages=0):
        current = 1
        while True:
            biz = {"instId": inst_id, "current": current, "size": size}
            if extra:
                biz.update(extra)
            result = self.call(method, biz)
            records = result.get("records") or []
            yield result, records
            has_next = result.get("hasNext")
            pages = int(float(result.get("pages") or 0))
            if max_pages and current >= max_pages:
                break
            if has_next is False:
                break
            if pages and current >= pages:
                break
            if not records:
                break
            current += 1


class Sink:
    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path, timeout=30)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA busy_timeout=5000")

    def close(self):
        self.conn.close()

    def init_schema(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS xiaomai_sync_runs (
          id INTEGER PRIMARY KEY AUTOINCREMENT, sync_type TEXT NOT NULL, start_date TEXT, end_date TEXT,
          status TEXT NOT NULL, campuses_json TEXT, started_at TEXT NOT NULL, finished_at TEXT,
          totals_json TEXT, error TEXT
        );
        CREATE TABLE IF NOT EXISTS xiaomai_students (
          student_id TEXT PRIMARY KEY, campus TEXT NOT NULL, inst_id TEXT, student_name TEXT, student_type TEXT,
          phone TEXT, class_names TEXT, raw_json TEXT NOT NULL, updated_at TEXT NOT NULL, sync_run_id INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_xm_students_campus ON xiaomai_students(campus);
        CREATE TABLE IF NOT EXISTS xiaomai_courses (
          course_id TEXT PRIMARY KEY, campus TEXT NOT NULL, inst_id TEXT, course_name TEXT, status TEXT,
          course_type TEXT, raw_json TEXT NOT NULL, updated_at TEXT NOT NULL, sync_run_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS xiaomai_classes (
          class_id TEXT PRIMARY KEY, campus TEXT NOT NULL, inst_id TEXT, class_name TEXT, state TEXT,
          student_num REAL, course_names TEXT, raw_json TEXT NOT NULL, updated_at TEXT NOT NULL, sync_run_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS xiaomai_roll_calls (
          roll_call_id TEXT PRIMARY KEY, campus TEXT NOT NULL, inst_id TEXT, record_date TEXT, student_id TEXT,
          student_name TEXT, class_id TEXT, class_name TEXT, class_state TEXT, checked_class_hour REAL NOT NULL DEFAULT 0,
          checked_cost REAL NOT NULL DEFAULT 0, teacher_names TEXT, raw_json TEXT NOT NULL, updated_at TEXT NOT NULL,
          sync_run_id INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_xm_roll_date_campus ON xiaomai_roll_calls(record_date, campus);
        CREATE TABLE IF NOT EXISTS xiaomai_hour_costs (
          hour_cost_id TEXT PRIMARY KEY, campus TEXT NOT NULL, inst_id TEXT, checked_date TEXT, student_id TEXT,
          student_name TEXT, checked_cost REAL NOT NULL DEFAULT 0, checked_purchase_lessons REAL NOT NULL DEFAULT 0,
          checked_gift_lessons REAL NOT NULL DEFAULT 0, state TEXT, raw_json TEXT NOT NULL, updated_at TEXT NOT NULL,
          sync_run_id INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_xm_hour_date_campus ON xiaomai_hour_costs(checked_date, campus);
        CREATE TABLE IF NOT EXISTS xiaomai_trades (
          voucher_id TEXT PRIMARY KEY, campus TEXT NOT NULL, inst_id TEXT, create_date TEXT, operation_date TEXT,
          business_state TEXT, business_type TEXT, payment_type TEXT, paid_amount REAL NOT NULL DEFAULT 0,
          receivable_amount REAL NOT NULL DEFAULT 0, student_id TEXT, student_name TEXT, raw_json TEXT NOT NULL,
          updated_at TEXT NOT NULL, sync_run_id INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_xm_trades_create_campus ON xiaomai_trades(create_date, campus);

        CREATE TABLE IF NOT EXISTS xiaomai_hour_accounts (
          account_id TEXT PRIMARY KEY,
          campus TEXT NOT NULL,
          inst_id TEXT,
          student_id TEXT NOT NULL,
          student_name TEXT,
          course_id TEXT,
          course_name TEXT,
          course_fee_type TEXT,
          state TEXT,
          purchase_lessons REAL NOT NULL DEFAULT 0,
          gift_lessons REAL NOT NULL DEFAULT 0,
          finish_purchase_lessons REAL NOT NULL DEFAULT 0,
          finish_gift_lessons REAL NOT NULL DEFAULT 0,
          left_purchase_valid_lessons REAL NOT NULL DEFAULT 0,
          left_gift_valid_lessons REAL NOT NULL DEFAULT 0,
          purchase_months INTEGER NOT NULL DEFAULT 0,
          gift_months INTEGER NOT NULL DEFAULT 0,
          finish_purchase_months INTEGER NOT NULL DEFAULT 0,
          finish_gift_months INTEGER NOT NULL DEFAULT 0,
          left_purchase_months INTEGER NOT NULL DEFAULT 0,
          left_gift_months INTEGER NOT NULL DEFAULT 0,
          total_cost REAL NOT NULL DEFAULT 0,
          finish_cost REAL NOT NULL DEFAULT 0,
          left_cost REAL NOT NULL DEFAULT 0,
          raw_json TEXT NOT NULL,
          updated_at TEXT NOT NULL,
          sync_run_id INTEGER
        );
        CREATE INDEX IF NOT EXISTS idx_xm_hour_accounts_student ON xiaomai_hour_accounts(student_id);
        CREATE INDEX IF NOT EXISTS idx_xm_hour_accounts_campus_state ON xiaomai_hour_accounts(campus, state);

        -- OPS_PATCH_INST_REPORT
        CREATE TABLE IF NOT EXISTS xiaomai_inst_reports (
          campus TEXT NOT NULL,
          report_month TEXT NOT NULL,
          student_count INTEGER NOT NULL DEFAULT 0,
          total_cost REAL NOT NULL DEFAULT 0,
          total_revenue REAL NOT NULL DEFAULT 0,
          attendance_rate REAL NOT NULL DEFAULT 0,
          raw_json TEXT NOT NULL DEFAULT '{}',
          updated_at TEXT NOT NULL,
          sync_run_id INTEGER,
          PRIMARY KEY (campus, report_month)
        );
        """)
        self.conn.commit()

    def start_run(self, sync_type, start_date, end_date, campuses):
        cur = self.conn.execute(
            """
            INSERT INTO xiaomai_sync_runs
            (sync_type, start_date, end_date, status, campuses_json, started_at)
            VALUES (?,?,?,?,?,?)
            """,
            (sync_type, start_date, end_date, "running", json.dumps(campuses, ensure_ascii=False), now_text()),
        )
        self.conn.commit()
        return cur.lastrowid

    def finish_run(self, run_id, status, totals, error=""):
        self.conn.execute(
            "UPDATE xiaomai_sync_runs SET status=?, finished_at=?, totals_json=?, error=? WHERE id=?",
            (status, now_text(), json.dumps(totals, ensure_ascii=False, sort_keys=True), error, run_id),
        )
        self.conn.commit()

    def upsert_students(self, campus, inst_id, rows, run_id):
        now = now_text()
        for r in rows:
            sid = stable_id("student", r, ["studentId"])
            classes = ",".join(c.get("className", "") for c in (r.get("classList") or []) if c.get("className"))
            phone = ""
            contacts = r.get("contactList") or []
            if contacts:
                phone = contacts[0].get("phone", "")
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_students
                (student_id, campus, inst_id, student_name, student_type, phone, class_names, raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?,?)
                """,
                (sid, campus, inst_id, r.get("studentName", ""), r.get("type", ""), phone, classes,
                 json.dumps(r, ensure_ascii=False, sort_keys=True), now, run_id),
            )

    def upsert_courses(self, campus, inst_id, rows, run_id):
        now = now_text()
        for r in rows:
            cid = stable_id("course", r, ["courseId"])
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_courses
                (course_id, campus, inst_id, course_name, status, course_type, raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?)
                """,
                (cid, campus, inst_id, r.get("courseName", ""), r.get("status", ""), r.get("type", ""),
                 json.dumps(r, ensure_ascii=False, sort_keys=True), now, run_id),
            )

    def upsert_classes(self, campus, inst_id, rows, run_id):
        now = now_text()
        for r in rows:
            cid = stable_id("class", r, ["classId"])
            course_names = ",".join(c.get("courseName", "") for c in (r.get("courseList") or []) if c.get("courseName"))
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_classes
                (class_id, campus, inst_id, class_name, state, student_num, course_names, raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?,?)
                """,
                (cid, campus, inst_id, r.get("className", ""), r.get("state", ""), float(r.get("studentNum") or 0),
                 course_names, json.dumps(r, ensure_ascii=False, sort_keys=True), now, run_id),
            )

    def upsert_roll_calls(self, campus, inst_id, rows, run_id):
        now = now_text()
        for r in rows:
            rid = stable_id("roll", r, ["studentRollCallId", "checkRecordId", "scheduleId", "studentId", "classStartDate"])
            teachers = ",".join(t.get("name", "") for t in (r.get("classTeachers") or []) if t.get("name"))
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_roll_calls
                (roll_call_id, campus, inst_id, record_date, student_id, student_name, class_id, class_name,
                 class_state, checked_class_hour, checked_cost, teacher_names, raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (rid, campus, inst_id, ms_to_date(r.get("classStartDate")), r.get("studentId", ""), r.get("studentName", ""),
                 r.get("classId", ""), r.get("className", ""), r.get("classState", ""), float(r.get("checkedClassHour") or 0),
                 float(r.get("checkedCost") or 0), teachers, json.dumps(r, ensure_ascii=False, sort_keys=True), now, run_id),
            )

    def upsert_hour_costs(self, campus, inst_id, rows, run_id):
        now = now_text()
        for r in rows:
            hid = stable_id("hour", r, ["hourCostId", "checkRecordId", "studentId", "checkedDate"])
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_hour_costs
                (hour_cost_id, campus, inst_id, checked_date, student_id, student_name, checked_cost,
                 checked_purchase_lessons, checked_gift_lessons, state, raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (hid, campus, inst_id, ms_to_date(r.get("checkedDate")), r.get("studentId", ""), r.get("studentName", ""),
                 float(r.get("checkedCost") or 0), float(r.get("checkedPurchaseLessons") or 0),
                 float(r.get("checkedGiftLessons") or 0), r.get("state", ""),
                 json.dumps(r, ensure_ascii=False, sort_keys=True), now, run_id),
            )

    def upsert_trades(self, campus, inst_id, rows, run_id):
        now = now_text()
        for r in rows:
            vid = stable_id("trade", r, ["voucherId", "businessNo"])
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_trades
                (voucher_id, campus, inst_id, create_date, operation_date, business_state, business_type,
                 payment_type, paid_amount, receivable_amount, student_id, student_name, raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (vid, campus, inst_id, ms_to_date(r.get("createTime")), ms_to_date(r.get("operationDate")),
                 r.get("businessState", ""), r.get("businessType", ""), r.get("paymentType", ""),
                 float(r.get("paidAmount") or 0), float(r.get("receivableAmount") or 0),
                 r.get("studentId", ""), r.get("studentName", ""),
                 json.dumps(r, ensure_ascii=False, sort_keys=True), now, run_id),
            )

    def upsert_hour_accounts(self, campus, inst_id, student_id, student_name, rows, run_id):
        now = now_text()
        self.conn.execute(
            "DELETE FROM xiaomai_hour_accounts WHERE inst_id=? AND student_id=?",
            (str(inst_id), str(student_id)),
        )
        for r in rows:
            course_info = r.get("courseInfo") or {}
            course_id = str(r.get("courseId") or course_info.get("id") or "")
            fee_type = str(r.get("courseFeeType") or "")
            account_id = "|".join([str(inst_id), str(student_id), course_id, fee_type])
            self.conn.execute(
                """
                INSERT OR REPLACE INTO xiaomai_hour_accounts
                (account_id, campus, inst_id, student_id, student_name, course_id, course_name, course_fee_type, state,
                 purchase_lessons, gift_lessons, finish_purchase_lessons, finish_gift_lessons,
                 left_purchase_valid_lessons, left_gift_valid_lessons,
                 purchase_months, gift_months, finish_purchase_months, finish_gift_months,
                 left_purchase_months, left_gift_months, total_cost, finish_cost, left_cost,
                 raw_json, updated_at, sync_run_id)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    account_id,
                    campus,
                    str(inst_id),
                    str(student_id),
                    student_name or "",
                    course_id,
                    course_info.get("name", ""),
                    fee_type,
                    r.get("state", ""),
                    float(r.get("purchaseLessons") or 0),
                    float(r.get("giftLessons") or 0),
                    float(r.get("finishPurchaseLessons") or 0),
                    float(r.get("finishGiftLessons") or 0),
                    float(r.get("leftPurchaseValidLessons") or 0),
                    float(r.get("leftGiftValidLessons") or 0),
                    int(float(r.get("purchaseMonths") or 0)),
                    int(float(r.get("giftMonths") or 0)),
                    int(float(r.get("finishPurchaseMonths") or 0)),
                    int(float(r.get("finishGiftMonths") or 0)),
                    int(float(r.get("leftPurchaseMonths") or 0)),
                    int(float(r.get("leftGiftMonths") or 0)),
                    float(r.get("totalCost") or 0),
                    float(r.get("finishCost") or 0),
                    float(r.get("leftCost") or 0),
                    json.dumps(r, ensure_ascii=False, sort_keys=True),
                    now,
                    run_id,
                ),
            )


def sync_dataset(client, sink, run_id, campus, inst_id, method, writer, extra=None, size=50, max_pages=0):
    total = 0
    pages = 0
    for _, records in client.page(method, inst_id, extra=extra, size=size, max_pages=max_pages):
        pages += 1
        writer(campus, inst_id, records, run_id)
        total += len(records)
        sink.conn.commit()
    return {"records": total, "pages": pages}


def sync_hour_accounts(client, sink, run_id, campus_name, inst_id, max_students=0):
    rows = sink.conn.execute(
        """
        SELECT student_id, student_name
        FROM xiaomai_students
        WHERE campus=? AND inst_id=? AND student_id != '' AND student_type='NORMAL'
        ORDER BY student_name
        """,
        (campus_name, str(inst_id)),
    ).fetchall()
    totals = {"students": 0, "records": 0, "errors": 0, "method": "open.listStudentClassHourInfo"}
    for idx, student in enumerate(rows, start=1):
        if max_students and idx > max_students:
            totals["truncated"] = True
            break
        student_id = str(student["student_id"])
        student_name = student["student_name"] or ""
        try:
            result = client.call(
                "open.listStudentClassHourInfo",
                {"instId": str(inst_id), "studentId": student_id},
            )
            if isinstance(result, dict) and "records" in result:
                accounts = result.get("records") or []
            elif isinstance(result, list):
                accounts = result
            else:
                accounts = [result] if result else []
            sink.upsert_hour_accounts(campus_name, inst_id, student_id, student_name, accounts, run_id)
            totals["students"] += 1
            totals["records"] += len(accounts)
            if idx % 50 == 0:
                sink.conn.commit()
        except Exception as exc:
            totals["errors"] += 1
            samples = totals.setdefault("error_samples", [])
            if len(samples) < 5:
                samples.append({"student_id": student_id, "student_name": student_name, "error": str(exc)})
    sink.conn.commit()
    return totals


# OPS_PATCH_INST_REPORT_HELPER
def sync_inst_reports(client, sink, run_id, campus_name, inst_id, month_start, month_end):
    start_time = month_start + " 00:00:00"
    end_time = month_end + " 23:59:59"
    report_month = month_start[:7]
    totals = {"records": 0, "pages": 0}
    try:
        for page, records in client.page(
            "open.getInstReport",
            inst_id,
            extra={"instIds": [inst_id], "dateType": "MONTH", "startTime": start_time, "endTime": end_time},
            size=10,
        ):
            totals["pages"] += 1
            now = now_text()
            for rec in records:
                sink.conn.execute(
                    """
                    INSERT OR REPLACE INTO xiaomai_inst_reports
                    (campus, report_month, student_count, total_cost, total_revenue, attendance_rate, raw_json, updated_at, sync_run_id)
                    VALUES (?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        campus_name,
                        report_month,
                        int(rec.get("studentCount") or 0),
                        float(rec.get("totalCost") or 0),
                        float(rec.get("totalRevenue") or rec.get("receivableAmount") or 0),
                        float(rec.get("attendanceRate") or 0),
                        json.dumps(rec, ensure_ascii=False, sort_keys=True),
                        now,
                        run_id,
                    ),
                )
                totals["records"] += 1
            sink.conn.commit()
    except Exception:
        return {"records": 0, "pages": 0, "skipped": True}
    return totals


def main():
    parser = argparse.ArgumentParser(description="Jingrui Xiaomai read-only sync")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--trades-days", type=int, default=90, help="order sync window days")
    parser.add_argument("--start-date", default="")
    parser.add_argument("--end-date", default="")
    parser.add_argument("--campus", action="append", default=[])
    parser.add_argument("--size", type=int, default=50)
    parser.add_argument("--max-pages", type=int, default=0, help="testing guard; 0 means no limit")
    parser.add_argument("--max-hour-account-students", type=int, default=0, help="testing guard for open.listStudentClassHourInfo")
    args = parser.parse_args()

    if not CONFIG_PATH.exists():
        raise SystemExit(f"missing config: {CONFIG_PATH}")
    end_date = args.end_date or datetime.now().strftime("%Y-%m-%d")
    start_date = args.start_date or (datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=max(args.days - 1, 0))).strftime("%Y-%m-%d")
    trade_start_date = (datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=max(getattr(args, "trades_days", args.days) - 1, 0))).strftime("%Y-%m-%d")
    trade_start_ms = int(datetime.strptime(trade_start_date, "%Y-%m-%d").timestamp() * 1000)
    start_ms = int(datetime.strptime(start_date, "%Y-%m-%d").timestamp() * 1000)
    end_ms = int((datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)).timestamp() * 1000 - 1)

    client = XiaomaiClient(CONFIG_PATH)
    campuses = client.campuses
    aliases = load_campus_aliases()
    selected = args.campus or list(campuses.keys())
    selected = [c for c in selected if c in campuses]
    if not selected:
        raise SystemExit("no matched campus")

    sink = Sink(load_daily_db_path())
    sink.init_schema()
    run_id = sink.start_run("xiaomai_readonly", start_date, end_date, selected)
    totals = {"campuses": {}, "start_date": start_date, "end_date": end_date}
    try:
        for campus in selected:
            inst_id = str(campuses[campus])
            campus_name = normalize_campus(campus, aliases)
            campus_total = {}
            campus_total["students"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.getStudentPage", sink.upsert_students, size=args.size, max_pages=args.max_pages)
            campus_total["courses"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.getCoursePage", sink.upsert_courses, size=args.size, max_pages=args.max_pages)
            campus_total["classes"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.pageClass", sink.upsert_classes, size=args.size, max_pages=args.max_pages)
            date_extra = {"classDateStart": start_ms, "classDateEnd": end_ms}
            campus_total["roll_calls"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.pageAllStudentRollCall", sink.upsert_roll_calls, extra=date_extra, size=args.size, max_pages=args.max_pages)
            hour_extra = {"checkedDateStart": start_ms, "checkedDateEnd": end_ms}
            campus_total["hour_costs"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.getHourCostPage", sink.upsert_hour_costs, extra=hour_extra, size=args.size, max_pages=args.max_pages)
            trade_extra = {"createStart": trade_start_ms, "createEnd": end_ms}
            campus_total["trades"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.getTradePage", sink.upsert_trades, extra=trade_extra, size=args.size, max_pages=args.max_pages)
            campus_total["hour_accounts"] = sync_hour_accounts(client, sink, run_id, campus_name, inst_id, max_students=args.max_hour_account_students)
            # OPS_PATCH_INST_REPORT_CALL
            month_end = end_date
            month_start = datetime.strptime(end_date, "%Y-%m-%d").replace(day=1).strftime("%Y-%m-%d")
            campus_total["inst_reports"] = sync_inst_reports(client, sink, run_id, campus_name, inst_id, month_start, month_end)

            totals["campuses"][campus_name] = campus_total
        sink.finish_run(run_id, "success", totals)
        print(json.dumps({"success": True, "run_id": run_id, "campus_count": len(selected), "start_date": start_date, "end_date": end_date}, ensure_ascii=False))
    except Exception as exc:
        sink.finish_run(run_id, "failed", totals, str(exc))
        raise
    finally:
        sink.close()


if __name__ == "__main__":
    main()

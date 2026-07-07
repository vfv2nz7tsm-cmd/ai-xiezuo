#!/usr/bin/env python3
"""为生产 xiaomai_sync.py 增加 xiaomai_inst_reports 月报同步（幂等补丁）。"""

from __future__ import annotations

import sys
from pathlib import Path

MARKER = "# OPS_PATCH_INST_REPORT"


def patch(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if MARKER in text:
        print("already patched")
        return

    schema_add = f'''
        {MARKER}
        CREATE TABLE IF NOT EXISTS xiaomai_inst_reports (
          campus TEXT NOT NULL,
          report_month TEXT NOT NULL,
          student_count INTEGER NOT NULL DEFAULT 0,
          total_cost REAL NOT NULL DEFAULT 0,
          total_revenue REAL NOT NULL DEFAULT 0,
          attendance_rate REAL NOT NULL DEFAULT 0,
          raw_json TEXT NOT NULL DEFAULT '{{}}',
          updated_at TEXT NOT NULL,
          sync_run_id INTEGER,
          PRIMARY KEY (campus, report_month)
        );
'''

    if "CREATE TABLE IF NOT EXISTS xiaomai_trades" in text and MARKER not in text:
        text = text.replace(
            '        CREATE INDEX IF NOT EXISTS idx_xm_trades_create_campus ON xiaomai_trades(create_date, campus);\n        """)',
            '        CREATE INDEX IF NOT EXISTS idx_xm_trades_create_campus ON xiaomai_trades(create_date, campus);\n'
            + schema_add
            + '        """)',
            1,
        )

    helper = f'''
{MARKER}_HELPER
def sync_inst_reports(client, sink, run_id, campus_name, inst_id, month_start, month_end):
    start_time = month_start + " 00:00:00"
    end_time = month_end + " 23:59:59"
    report_month = month_start[:7]
    totals = {{"records": 0, "pages": 0}}
    try:
        for page, records in client.page(
            "open.getInstReport",
            inst_id,
            extra={{"instIds": [inst_id], "dateType": "MONTH", "startTime": start_time, "endTime": end_time}},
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
        return {{"records": 0, "pages": 0, "skipped": True}}
    return totals

'''

    if "def main():" in text and f"{MARKER}_HELPER" not in text:
        text = text.replace("\ndef main():", helper + "\ndef main():", 1)

    call = f'''
            {MARKER}_CALL
            month_end = end_date
            month_start = datetime.strptime(end_date, "%Y-%m-%d").replace(day=1).strftime("%Y-%m-%d")
            campus_total["inst_reports"] = sync_inst_reports(client, sink, run_id, campus_name, inst_id, month_start, month_end)
'''
    anchor = '            campus_total["trades"] = sync_dataset(client, sink, run_id, campus_name, inst_id, "open.getTradePage", sink.upsert_trades, extra=trade_extra, size=args.size, max_pages=args.max_pages)'
    if anchor in text and f"{MARKER}_CALL" not in text:
        text = text.replace(anchor, anchor + call, 1)

    path.write_text(text, encoding="utf-8")
    print("patched", path)


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "/opt/jingrui-daily-v2/tools/xiaomai_sync.py")
    patch(target)

#!/usr/bin/env python3
"""本地逻辑自检：my_reports 花名册校验与 SQL 查询（不依赖生产）。"""
import importlib.util
import json
import sqlite3
import sys
import tempfile
import types
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

# 生产环境由 route_table 提供装饰器；本地测试用空实现
if "route_table" not in sys.modules:
    rt = types.ModuleType("route_table")
    rt.register_route = lambda *a, **k: (lambda fn: fn)
    sys.modules["route_table"] = rt

ROUTE_FILE = Path(__file__).resolve().parent / "routes" / "my_reports.py"
spec = importlib.util.spec_from_file_location("my_reports", ROUTE_FILE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class FakeHttp:
    def __init__(self, roster):
        self.store = SimpleNamespace(get_roster_config=lambda: roster)
        self._payload = None
        self._status = 200

    def send_json(self, payload, status=200):
        self._payload = payload
        self._status = status


def test_roster_gate_and_query():
    roster = {
        "十二小校区": [{"name": "杨金全", "role": "coach", "need_report": True}],
    }
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "reports.sqlite3"
        conn = sqlite3.connect(db)
        conn.execute(
            "CREATE TABLE reports (date TEXT, campus TEXT, type TEXT, name TEXT, payload_json TEXT, submitted_at TEXT)"
        )
        conn.execute(
            "INSERT INTO reports VALUES (?,?,?,?,?,?)",
            (
                "2026-06-30",
                "十二小校区",
                "coach",
                "杨金全",
                json.dumps({"consume_amt": 1200, "lessons": 3}, ensure_ascii=False),
                "2026-06-30 10:00:00",
            ),
        )
        conn.commit()
        conn.close()

        with patch.object(mod, "REPORTS_DB", str(db)):
            http = FakeHttp(roster)
            mod.my_reports(http, {"month": ["2026-06"], "campus": ["十二小校区"], "name": ["杨金全"]})
            assert http._status == 200
            assert http._payload["success"] is True
            assert len(http._payload["reports"]) == 1
            assert http._payload["reports"][0]["report"]["consume_amt"] == 1200

            http2 = FakeHttp(roster)
            mod.my_reports(http2, {"month": ["2026-06"], "campus": ["十二小校区"], "name": ["不存在"]})
            assert http2._payload["reports"] == []

    print("OK my_reports local test")


if __name__ == "__main__":
    test_roster_gate_and_query()

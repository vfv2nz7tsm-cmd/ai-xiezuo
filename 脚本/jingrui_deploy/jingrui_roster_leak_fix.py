#!/usr/bin/env python3
"""P0: /api/roster 免鉴权路径白名单过滤薪酬字段"""
import shutil
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
APP = BASE / "app.py"
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

FILTER_FN = '''
ROSTER_PUBLIC_FIELDS = ("name", "position", "role", "need_report", "status", "supervisor")


def filter_roster_public(roster_dict):
    """未鉴权请求：只返回选身份所需字段，剔除薪酬等敏感信息。"""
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
'''

LOAD_METHOD = '''
    def load_roster_data(self):
        roster = self.store.get_roster_config()
        if roster:
            return roster
        roster_file = self.cfg.get("roster_file", "")
        if roster_file and os.path.exists(roster_file):
            with open(roster_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"campuses": self.cfg.get("campuses", [])}
'''

PUBLIC_BLOCK = """        # PUBLIC_READ: /api/roster GET 兼容期免鉴权（花名册只读）
        if path == "/api/roster":
            roster = self.store.get_roster_config()
            if roster:
                self.send_json(roster)
            else:
                roster_file = self.cfg.get("roster_file", "")
                if roster_file and os.path.exists(roster_file):
                    with open(roster_file, "r", encoding="utf-8") as f:
                        self.send_json(json.load(f))
                else:
                    self.send_json({"campuses": self.cfg.get("campuses", [])})
            return"""

PUBLIC_BLOCK_NEW = """        # PUBLIC_READ: /api/roster GET 兼容期免鉴权（花名册只读，字段白名单）
        if path == "/api/roster":
            self.send_json(filter_roster_public(self.load_roster_data()))
            return"""

AUTH_BLOCK = """        if path == "/api/roster":
            roster = self.store.get_roster_config()
            if roster:
                self.send_json(roster)
            else:
                roster_file = self.cfg.get("roster_file", "")
                if roster_file and os.path.exists(roster_file):
                    with open(roster_file, "r", encoding="utf-8") as f:
                        self.send_json(json.load(f))
                else:
                    self.send_json({"campuses": self.cfg.get("campuses", [])})
            return"""

AUTH_BLOCK_NEW = """        if path == "/api/roster":
            self.send_json(self.load_roster_data())
            return"""


def main():
    shutil.copy2(APP, APP.with_suffix(f".py.bak.roster_leak_{STAMP}"))
    t = APP.read_text(encoding="utf-8")

    if "def filter_roster_public" not in t:
        t = t.replace(
            "def normalize_campus_name(campus, aliases=None):",
            FILTER_FN.strip() + "\n\n\ndef normalize_campus_name(campus, aliases=None):",
            1,
        )

    if "def load_roster_data(self):" not in t:
        t = t.replace(
            "    def token_ok(self):",
            LOAD_METHOD.strip() + "\n\n    def token_ok(self):",
            1,
        )

    if PUBLIC_BLOCK in t:
        t = t.replace(PUBLIC_BLOCK, PUBLIC_BLOCK_NEW, 1)
    else:
        raise SystemExit("PUBLIC roster block not found")

    # Replace authenticated block (only the second occurrence after admin/config)
    if AUTH_BLOCK in t:
        # replace last occurrence (authenticated path)
        idx = t.rfind(AUTH_BLOCK)
        if idx < 0:
            raise SystemExit("auth roster block not found")
        t = t[:idx] + AUTH_BLOCK_NEW + t[idx + len(AUTH_BLOCK):]

    APP.write_text(t, encoding="utf-8")
    import py_compile
    py_compile.compile(str(APP), doraise=True)
    print("OK roster leak fix", STAMP)


if __name__ == "__main__":
    main()

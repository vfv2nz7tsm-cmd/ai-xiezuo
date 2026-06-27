#!/usr/bin/env python3
from pathlib import Path

p = Path("/opt/jingrui-daily-v2/html/report_goal_widget.js")
bak = Path("/opt/jingrui-daily-v2/html/report_goal_widget.js.bak.token_sec_20260618_001148")
if bak.exists():
    text = bak.read_text(encoding="utf-8")
else:
    text = p.read_text(encoding="utf-8")

text = text.replace(
    """    _api(path) {
      const t = this.cfg.token;
      const sep = path.includes('?') ? '&' : '?';
      return `${this.cfg.apiServer}${path}${sep}token=${encodeURIComponent(t)}`;
    },""",
    """    _api(path) {
      return `${this.cfg.apiServer}${path}`;
    },""",
)

cred = ", { credentials: 'include' }"
out = []
for line in text.splitlines():
    if "fetch(this._api(" in line and "credentials" not in line:
        s = line.rstrip()
        if s.endswith(")),"):
            line = s[:-3] + cred + "),"
        elif s.endswith("),"):
            line = s[:-2] + cred + "),"
    out.append(line)

text_fixed = "\n".join(out) + "\n"
text_fixed = text_fixed.replace(
    "          body: JSON.stringify({ month, campus, name, revenue, consume }),\n        });",
    "          body: JSON.stringify({ month, campus, name, revenue, consume }),\n          credentials: 'include',\n        });",
)

p.write_text(text_fixed, encoding="utf-8")
print("OK")

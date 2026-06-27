from pathlib import Path
p = Path("/opt/jingrui-daily-v2/html/entry.html")
t = p.read_text(encoding="utf-8")
old = "    const r = await fetch(API_SERVER + path, { signal: ctrl.signal, credentials: 'include' });"
new = (
    "    let url = API_SERVER + path;\n"
    "    const ct = (typeof JR !== 'undefined' && JR.compatToken) ? JR.compatToken() : '';\n"
    "    if (ct) url += (url.includes('?') ? '&' : '?') + 'token=' + encodeURIComponent(ct);\n"
    "    const r = await fetch(url, { signal: ctrl.signal, credentials: 'include' });"
)
if old not in t:
    raise SystemExit("pattern not found")
p.write_text(t.replace(old, new, 1), encoding="utf-8")
print("patched entry")

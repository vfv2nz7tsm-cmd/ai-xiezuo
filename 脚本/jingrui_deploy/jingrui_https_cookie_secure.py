#!/usr/bin/env python3
"""HTTPS 收尾：jr_session Cookie 加 Secure + 检查 certbot 续期"""
from pathlib import Path

path = Path("/opt/jingrui-daily-v2/routes/legacy_session.py")
text = path.read_text(encoding="utf-8")

old_set = (
    '        f"{SESSION_COOKIE}={urllib.parse.quote(sid)}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SESSION_MAX_AGE}",'
)
new_set = (
    '        f"{SESSION_COOKIE}={urllib.parse.quote(sid)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age={SESSION_MAX_AGE}",'
)
old_clear = (
    '    http.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0")'
)
new_clear = (
    '    http.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0")'
)

if "Secure" not in text:
    if old_set not in text or old_clear not in text:
        raise SystemExit("legacy_session.py cookie pattern not found")
    text = text.replace(old_set, new_set).replace(old_clear, new_clear)
    path.write_text(text, encoding="utf-8")
    print("patched Secure flag")
else:
    print("Secure already present")

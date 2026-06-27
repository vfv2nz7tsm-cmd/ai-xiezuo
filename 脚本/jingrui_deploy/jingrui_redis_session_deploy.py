#!/usr/bin/env python3
"""鲸锐日报 Redis Session 迁移部署"""
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")

REDIS_CLIENT = '''"""Redis session helpers for jr_session cookie."""
import redis

_client = redis.Redis(host="localhost", port=6379, db=1, decode_responses=True)

SESSION_PREFIX = "jr:session:"
SESSION_TTL = 30 * 24 * 3600


def session_set(sid: str, role: str) -> None:
    _client.setex(SESSION_PREFIX + sid, SESSION_TTL, role)


def session_get(sid: str):
    return _client.get(SESSION_PREFIX + sid)


def session_del(sid: str) -> None:
    _client.delete(SESSION_PREFIX + sid)
'''

LEGACY_SESSION = '''"""
Legacy access_token → httpOnly jr_session cookie（兼容期，Redis 持久化）。
"""
import secrets
import urllib.parse

from route_table import register_route
from utils.redis_client import session_del, session_get, session_set

SESSION_COOKIE = "jr_session"
SESSION_MAX_AGE = 30 * 24 * 3600


def _cookie_token(http, name: str) -> str:
    cookie = http.headers.get("Cookie") or ""
    for part in cookie.split(";"):
        part = part.strip()
        if part.startswith(name + "="):
            return urllib.parse.unquote(part.split("=", 1)[1])
    return ""


def legacy_session_ok(http) -> bool:
    sid = _cookie_token(http, SESSION_COOKIE)
    if not sid:
        return False
    return bool(session_get(sid))


def _set_session_cookie(http, sid: str):
    http.send_header(
        "Set-Cookie",
        f"{SESSION_COOKIE}={urllib.parse.quote(sid)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age={SESSION_MAX_AGE}",
    )


def _clear_session_cookie(http):
    http.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0")


def _send_json_cookie(http, payload, set_cookie_fn=None, status=200):
    http.send_response(status)
    http.send_header("Content-Type", "application/json; charset=utf-8")
    if set_cookie_fn:
        set_cookie_fn(http)
    http.end_headers()
    import json
    http.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))


def _legacy_token_from_request(http, body):
    body = body or {}
    token = (body.get("token") or "").strip()
    if token:
        return token
    from urllib.parse import parse_qs, urlparse
    params = parse_qs(urlparse(http.path).query)
    return (params.get("token") or [""])[0].strip()


@register_route("POST", "/api/auth/exchange", requires_token=False)
def auth_exchange(http, body):
    expected = (http.cfg.get("access_token") or "").strip()
    token = _legacy_token_from_request(http, body)
    if not expected or token != expected:
        http.send_json({"success": False, "error": "无效凭证"}, status=401)
        return
    sid = secrets.token_urlsafe(32)
    session_set(sid, "hq")

    def _set(http_):
        _set_session_cookie(http_, sid)

    _send_json_cookie(http, {"success": True}, _set)


@register_route("POST", "/api/auth/logout", requires_token=False)
def auth_logout(http, body):
    sid = _cookie_token(http, SESSION_COOKIE)
    if sid:
        session_del(sid)

    def _clear(http_):
        _clear_session_cookie(http_)

    _send_json_cookie(http, {"success": True}, _clear)
'''


def main():
    utils = BASE / "utils"
    utils.mkdir(exist_ok=True)
    (utils / "__init__.py").touch(exist_ok=True)

    rc = utils / "redis_client.py"
    if rc.exists():
        rc.rename(rc.with_suffix(".py.bak.redis_" + __import__("datetime").datetime.now().strftime("%Y%m%d_%H%M%S")))

    ls = BASE / "routes" / "legacy_session.py"
    if ls.exists():
        import shutil
        from datetime import datetime
        shutil.copy2(ls, ls.with_suffix(".py.bak.redis_" + datetime.now().strftime("%Y%m%d_%H%M%S")))

    rc.write_text(REDIS_CLIENT, encoding="utf-8")
    ls.write_text(LEGACY_SESSION, encoding="utf-8")
    print("OK redis session deploy")


if __name__ == "__main__":
    main()

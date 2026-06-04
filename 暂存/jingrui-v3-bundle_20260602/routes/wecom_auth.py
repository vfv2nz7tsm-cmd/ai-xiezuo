"""
企业微信 OAuth — 真实 code 交换 + 花名册绑定。
配置：/opt/jingrui-daily-v2/secure/wecom.json（600 权限，勿提交 git）
"""
import hashlib
import hmac
import json
import os
import sqlite3
import time
import urllib.parse
import urllib.request

from route_table import register_route

CONFIG_PATH = "/opt/jingrui-daily-v2/secure/wecom.json"
ROSTER_JSON = "/opt/jingrui-daily-v2/roster.json"
DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
SESSION_COOKIE = "jingrui_session"
SESSION_MAX_AGE = 86400 * 7
_TOKEN_CACHE = {"token": "", "exp": 0}


def _load_wecom():
    if not os.path.isfile(CONFIG_PATH):
        return None
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _session_secret(cfg):
    raw = cfg.get("session_secret") or ""
    if not raw or raw.startswith("REPLACE_"):
        raw = cfg.get("secret") or "change-me"
    return raw.encode("utf-8")


def _sign_session(payload: dict, secret: bytes) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    sig = hmac.new(secret, raw.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{raw}|{sig}"


def _verify_session(token: str, secret: bytes):
    if not token or "|" not in token:
        return None
    raw, sig = token.rsplit("|", 1)
    expect = hmac.new(secret, raw.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expect, sig):
        return None
    data = json.loads(raw)
    if data.get("exp", 0) < time.time():
        return None
    return data


def _http_get_json(url, timeout=12):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _access_token(cfg):
    global _TOKEN_CACHE
    now = time.time()
    if _TOKEN_CACHE["token"] and _TOKEN_CACHE["exp"] > now + 60:
        return _TOKEN_CACHE["token"]
    corp_id = cfg["corp_id"]
    secret = cfg["secret"]
    url = (
        "https://qyapi.weixin.qq.com/cgi-bin/gettoken?"
        f"corpid={urllib.parse.quote(corp_id)}&corpsecret={urllib.parse.quote(secret)}"
    )
    data = _http_get_json(url)
    if data.get("errcode") != 0:
        raise RuntimeError(data.get("errmsg") or "gettoken failed")
    _TOKEN_CACHE["token"] = data["access_token"]
    _TOKEN_CACHE["exp"] = now + int(data.get("expires_in", 7200))
    return _TOKEN_CACHE["token"]


def _userinfo_from_code(cfg, code):
    token = _access_token(cfg)
    url = (
        "https://qyapi.weixin.qq.com/cgi-bin/auth/getuserinfo?"
        f"access_token={urllib.parse.quote(token)}&code={urllib.parse.quote(code)}"
    )
    data = _http_get_json(url)
    if data.get("errcode") != 0:
        raise RuntimeError(data.get("errmsg") or "getuserinfo failed")
    return data.get("userid") or data.get("UserId") or ""


def _user_detail(cfg, userid):
    if not userid:
        return {}
    token = _access_token(cfg)
    url = (
        "https://qyapi.weixin.qq.com/cgi-bin/user/get?"
        f"access_token={urllib.parse.quote(token)}&userid={urllib.parse.quote(userid)}"
    )
    data = _http_get_json(url)
    if data.get("errcode") != 0:
        return {"userid": userid}
    return {
        "userid": userid,
        "name": data.get("name") or "",
        "mobile": data.get("mobile") or "",
        "position": data.get("position") or "",
        "department": data.get("department") or [],
    }


def _load_roster_flat():
    """扁平花名册：姓名、校区、岗位。来源 roster.json 或 staff_members。"""
    people = []
    if os.path.isfile(ROSTER_JSON):
        try:
            with open(ROSTER_JSON, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                for campus, lst in raw.items():
                    for p in lst or []:
                        if isinstance(p, dict) and p.get("name"):
                            people.append({
                                "name": p["name"].strip(),
                                "campus": campus,
                                "position": (p.get("position") or p.get("role") or "").strip(),
                                "phone": (p.get("phone") or p.get("mobile") or "").strip(),
                            })
        except Exception:
            pass
    if not people and os.path.isfile(DB):
        try:
            conn = sqlite3.connect(DB, timeout=10)
            conn.row_factory = sqlite3.Row
            cols = [r[1] for r in conn.execute("PRAGMA table_info(staff_members)").fetchall()]
            name_col = "name" if "name" in cols else None
            if name_col:
                q = "SELECT * FROM staff_members WHERE status IS NULL OR status != '离职'"
                try:
                    rows = conn.execute(q).fetchall()
                except Exception:
                    rows = conn.execute("SELECT * FROM staff_members").fetchall()
                for r in rows:
                    people.append({
                        "name": (r["name"] or "").strip(),
                        "campus": (r["campus"] if "campus" in cols else "") or "",
                        "position": (r["position"] if "position" in cols else "") or "",
                        "phone": (r["phone"] if "phone" in cols else "") or "",
                        "wecom_userid": (r["wecom_userid"] if "wecom_userid" in cols else "") or "",
                    })
            conn.close()
        except Exception:
            pass
    return people


def _init_wecom_map_table():
    conn = sqlite3.connect(DB, timeout=10)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS staff_wecom_map (
            wecom_userid TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            campus TEXT,
            position TEXT,
            updated_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


_init_wecom_map_table()


def _save_wecom_map(userid, name, campus, position):
    if not userid or not name:
        return
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.execute(
            """INSERT INTO staff_wecom_map (wecom_userid, name, campus, position, updated_at)
               VALUES (?,?,?,?,?)
               ON CONFLICT(wecom_userid) DO UPDATE SET
                 name=excluded.name, campus=excluded.campus,
                 position=excluded.position, updated_at=excluded.updated_at""",
            (userid, name, campus or "", position or "", ts),
        )
        conn.commit()


def _lookup_wecom_map(userid):
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM staff_wecom_map WHERE wecom_userid = ?", (userid,)
        ).fetchone()
        if row:
            return dict(row)
    return None


def _match_staff(userid, detail):
    """绑花名册：1) 已存 userid 映射 2) 企微姓名精确匹配 3) 手机号后四位（弱）"""
    cached = _lookup_wecom_map(userid)
    if cached:
        return cached

    roster = _load_roster_flat()
    wname = (detail.get("name") or "").strip()
    wmobile = (detail.get("mobile") or "").strip()

    for p in roster:
        if p.get("wecom_userid") and p["wecom_userid"] == userid:
            _save_wecom_map(userid, p["name"], p.get("campus"), p.get("position"))
            return {"wecom_userid": userid, "name": p["name"], "campus": p.get("campus"), "position": p.get("position")}

    if wname:
        hits = [p for p in roster if p["name"] == wname]
        if len(hits) == 1:
            p = hits[0]
            _save_wecom_map(userid, p["name"], p.get("campus"), p.get("position"))
            return {"wecom_userid": userid, "name": p["name"], "campus": p.get("campus"), "position": p.get("position")}
        if len(hits) > 1 and wmobile:
            tail = wmobile[-4:]
            for p in hits:
                if p.get("phone", "").endswith(tail):
                    _save_wecom_map(userid, p["name"], p.get("campus"), p.get("position"))
                    return {"wecom_userid": userid, "name": p["name"], "campus": p.get("campus"), "position": p.get("position")}

    return {
        "wecom_userid": userid,
        "name": wname or userid,
        "campus": "",
        "position": detail.get("position") or "",
        "unbound": True,
    }


def _set_session_cookie(http, token: str):
    http.send_header(
        "Set-Cookie",
        f"{SESSION_COOKIE}={urllib.parse.quote(token)}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SESSION_MAX_AGE}",
    )


@register_route("GET", "/api/wecom/config", requires_token=False)
def wecom_config(http, params):
    cfg = _load_wecom()
    if not cfg:
        http.send_json({
            "success": True,
            "configured": False,
            "hint": "部署 secure/wecom.json",
        })
        return
    http.send_json({
        "success": True,
        "configured": True,
        "corp_id": cfg.get("corp_id", ""),
        "agent_id": cfg.get("agent_id", ""),
        "redirect_uri": cfg.get("redirect_uri", ""),
        "oauth_scope": cfg.get("oauth_scope", "snsapi_base"),
    })


@register_route("GET", "/api/wecom/login-url", requires_token=False)
def login_url(http, params):
    cfg = _load_wecom()
    if not cfg or not cfg.get("corp_id") or not cfg.get("agent_id"):
        http.send_json({"success": False, "error": "wecom 未配置"}, status=503)
        return
    state = (params.get("state") or ["v3"])[0]
    redirect = cfg.get("redirect_uri") or ""
    scope = cfg.get("oauth_scope") or "snsapi_base"
    base = "https://open.weixin.qq.com/connect/oauth2/authorize"
    q = urllib.parse.urlencode({
        "appid": cfg["corp_id"],
        "redirect_uri": redirect,
        "response_type": "code",
        "scope": scope,
        "agentid": cfg["agent_id"],
        "state": state,
    })
    http.send_json({"success": True, "url": f"{base}?{q}#wechat_redirect"})


@register_route("GET", "/api/wecom/callback", requires_token=False)
def callback(http, params):
    code = (params.get("code") or [""])[0]
    cfg = _load_wecom()
    if not code:
        http.send_json({"success": False, "error": "missing code"}, status=400)
        return
    if not cfg:
        http.send_json({"success": False, "error": "wecom 未配置"}, status=503)
        return
    try:
        userid = _userinfo_from_code(cfg, code)
        detail = _user_detail(cfg, userid)
        staff = _match_staff(userid, detail)
        session_payload = {
            "userid": userid,
            "name": staff.get("name") or userid,
            "campus": staff.get("campus") or "",
            "position": staff.get("position") or "",
            "unbound": bool(staff.get("unbound")),
            "exp": time.time() + SESSION_MAX_AGE,
        }
        token = _sign_session(session_payload, _session_secret(cfg))
        http.send_response(302)
        _set_session_cookie(http, token)
        loc = "/summary.html"
        if staff.get("unbound"):
            loc = f"/summary.html?wecom_unbound=1"
        http.send_header("Location", loc)
        http.end_headers()
    except Exception as e:
        http.send_json({"success": False, "error": str(e)}, status=500)


@register_route("GET", "/api/wecom/session", requires_token=False)
def session(http, params):
    cfg = _load_wecom() or {}
    cookie = http.headers.get("Cookie") or ""
    token = ""
    for part in cookie.split(";"):
        part = part.strip()
        if part.startswith(SESSION_COOKIE + "="):
            token = urllib.parse.unquote(part.split("=", 1)[1])
            break
    data = _verify_session(token, _session_secret(cfg))
    if not data:
        http.send_json({"success": True, "logged_in": False})
        return
    http.send_json({"success": True, "logged_in": True, "user": data})


@register_route("POST", "/api/wecom/logout", requires_token=False)
def logout(http, body):
    http.send_response(200)
    http.send_header("Content-Type", "application/json; charset=utf-8")
    http.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; HttpOnly; Max-Age=0")
    http.end_headers()
    http.wfile.write(json.dumps({"success": True}).encode("utf-8"))

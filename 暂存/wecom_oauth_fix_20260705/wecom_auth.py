"""
企业微信 OAuth — 真实 code 交换 + 花名册绑定。
配置：/opt/jingrui-daily-v2/secure/wecom.json（600 权限，勿提交 git）
"""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
import urllib.parse
import urllib.request

from route_table import register_route

CONFIG_PATH = "/opt/jingrui-daily-v2/secure/wecom.json"
ROSTER_JSON = "/opt/jingrui-daily-v2/roster.json"
DB = "/opt/jingrui-daily-v2/data/reports.sqlite3"
SESSION_COOKIE = "jingrui_session"
OAUTH_STATE_COOKIE = "jingrui_oauth_state"
SESSION_MAX_AGE = 86400 * 7
OAUTH_STATE_MAX_AGE = 600
_TOKEN_CACHE = {"token": "", "exp": 0}

PLATFORM_CONSOLE = frozenset({
    "郭仲奇", "黄泳翔", "管恩惠", "石曼", "陈婷",
})


def _is_platform_console_staff(staff: dict) -> bool:
    """总部平台人员：名单内或花名册校区为总部。"""
    name = (staff.get("name") or "").strip()
    if name in PLATFORM_CONSOLE:
        return True
    if staff.get("unbound"):
        return False
    return (staff.get("campus") or "").strip() == "总部"


def _redirect_after_login(staff: dict, state: str) -> str:
    if _is_platform_console_staff(staff):
        return "/summary.html"
    if state == "entry":
        return "/entry.html"
    return "/summary.html"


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


def _init_oauth_state_table():
    conn = sqlite3.connect(DB, timeout=10)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS oauth_pending_states (
            state TEXT PRIMARY KEY,
            redirect_state TEXT NOT NULL,
            exp REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_oauth_pending_exp ON oauth_pending_states(exp)"
    )
    conn.commit()
    conn.close()


_init_oauth_state_table()


def _save_oauth_state(oauth_state, redirect_state, exp):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB, timeout=10) as conn:
        conn.execute("DELETE FROM oauth_pending_states WHERE exp < ?", (time.time(),))
        conn.execute(
            """INSERT OR REPLACE INTO oauth_pending_states
               (state, redirect_state, exp, created_at) VALUES (?,?,?,?)""",
            (oauth_state, redirect_state, float(exp), ts),
        )
        conn.commit()


def _peek_oauth_state(oauth_state):
    with sqlite3.connect(DB, timeout=10) as conn:
        row = conn.execute(
            "SELECT redirect_state, exp FROM oauth_pending_states WHERE state=?",
            (oauth_state,),
        ).fetchone()
    if not row or float(row[1]) < time.time():
        return None
    return row[0]


def _consume_oauth_state(oauth_state):
    with sqlite3.connect(DB, timeout=10) as conn:
        row = conn.execute(
            "SELECT redirect_state, exp FROM oauth_pending_states WHERE state=?",
            (oauth_state,),
        ).fetchone()
        if not row or float(row[1]) < time.time():
            return None
        conn.execute("DELETE FROM oauth_pending_states WHERE state=?", (oauth_state,))
        conn.commit()
        return row[0]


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


def _campuses_for_name(roster, name):
    """同名在花名册出现的全部校区（去重、保序）。"""
    campuses = []
    seen = set()
    for p in roster:
        if (p.get("name") or "").strip() != name:
            continue
        c = (p.get("campus") or "").strip()
        if c and c not in seen:
            seen.add(c)
            campuses.append(c)
    return campuses


def _apply_multi_campus(staff, roster):
    """若同名跨校区，补充 multi_campus / campuses（不覆盖已绑定的单校区事实）。"""
    if not staff or staff.get("unbound"):
        return staff
    name = (staff.get("name") or "").strip()
    if not name:
        return staff
    campuses = _campuses_for_name(roster, name)
    out = dict(staff)
    if len(campuses) > 1:
        out["multi_campus"] = True
        out["campuses"] = campuses
        cur = (out.get("campus") or "").strip()
        out["campus"] = cur if cur in campuses else campuses[0]
    else:
        out["multi_campus"] = False
        out["campuses"] = campuses if campuses else (
            [(out.get("campus") or "").strip()] if (out.get("campus") or "").strip() else []
        )
    return out


def _match_staff(userid, detail):
    """绑花名册：1) 已存 userid 映射 2) 企微姓名精确匹配 3) 手机号后四位（弱）"""
    roster = _load_roster_flat()

    cached = _lookup_wecom_map(userid)
    if cached:
        staff = {
            "wecom_userid": userid,
            "name": cached.get("name") or "",
            "campus": cached.get("campus") or "",
            "position": cached.get("position") or "",
            "unbound": False,
        }
        return _apply_multi_campus(staff, roster)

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
        if len(hits) > 1:
            if wmobile:
                tail = wmobile[-4:]
                for p in hits:
                    if p.get("phone", "").endswith(tail):
                        _save_wecom_map(userid, p["name"], p.get("campus"), p.get("position"))
                        return {
                            "wecom_userid": userid,
                            "name": p["name"],
                            "campus": p.get("campus"),
                            "position": p.get("position"),
                            "multi_campus": False,
                            "campuses": [p.get("campus")],
                        }
            campuses = _campuses_for_name(roster, wname)
            first = hits[0]
            return {
                "wecom_userid": userid,
                "name": wname,
                "campus": campuses[0],
                "campuses": campuses,
                "position": first.get("position") or "",
                "multi_campus": True,
                "unbound": False,
            }

    if wname in PLATFORM_CONSOLE:
        hits = [p for p in roster if p["name"] == wname]
        if len(hits) == 1:
            p = hits[0]
            _save_wecom_map(userid, p["name"], p.get("campus"), p.get("position"))
            return {
                "wecom_userid": userid,
                "name": p["name"],
                "campus": p.get("campus") or "总部",
                "position": p.get("position") or "",
                "unbound": False,
            }
        return {
            "wecom_userid": userid,
            "name": wname,
            "campus": "总部",
            "position": detail.get("position") or "平台管理",
            "unbound": False,
        }

    return {
        "wecom_userid": userid,
        "name": wname or userid,
        "campus": "",
        "position": detail.get("position") or "",
        "unbound": True,
    }


def assert_staff_self(http, name, campus=None, error_message="只能修改本人日报"):
    """企微 session 姓名与表单一致时放行；未绑定账号以手选身份为准；已映射 userid 可覆盖显示名差异。"""
    session = http.wecom_session() if hasattr(http, "wecom_session") else None
    if not session:
        return True
    form_name = (name or "").strip()
    if not form_name:
        http.send_json({"success": False, "error": error_message}, status=403)
        return False
    session_name = (session.get("name") or "").strip()
    if not session_name or session_name == form_name:
        return True
    if session.get("unbound"):
        return True
    userid = (session.get("userid") or "").strip()
    if userid:
        cached = _lookup_wecom_map(userid)
        if cached and (cached.get("name") or "").strip() == form_name:
            return True
        for p in _load_roster_flat():
            if (p.get("wecom_userid") or "").strip() == userid and p["name"] == form_name:
                return True
    form_campus = (campus or "").strip()
    session_campus = (session.get("campus") or "").strip()
    if form_campus and session_campus == form_campus and session_name == form_name:
        return True
    http.send_json({"success": False, "error": error_message}, status=403)
    return False


def _set_session_cookie(http, token: str):
    http.send_header(
        "Set-Cookie",
        f"{SESSION_COOKIE}={urllib.parse.quote(token)}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SESSION_MAX_AGE}",
    )


def _cookie_token(http, name: str) -> str:
    cookie = http.headers.get("Cookie") or ""
    for part in cookie.split(";"):
        part = part.strip()
        if part.startswith(name + "="):
            return urllib.parse.unquote(part.split("=", 1)[1])
    return ""


def _set_oauth_state_cookie(http, token: str):
    http.send_header(
        "Set-Cookie",
        f"{OAUTH_STATE_COOKIE}={urllib.parse.quote(token)}; Path=/; HttpOnly; SameSite=Lax; Max-Age={OAUTH_STATE_MAX_AGE}",
    )


def _clear_oauth_state_cookie(http):
    http.send_header("Set-Cookie", f"{OAUTH_STATE_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0")


def _send_json_with_headers(http, payload, headers=None, status=200):
    http.send_response(status)
    http.send_header("Content-Type", "application/json; charset=utf-8")
    for key, value in (headers or []):
        http.send_header(key, value)
    http.end_headers()
    http.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))


def _oauth_state_payload(http, cfg):
    token = _cookie_token(http, OAUTH_STATE_COOKIE)
    if not token:
        return "", None
    return token, _verify_session(token, _session_secret(cfg))


def _state_requires_oauth_cookie(state: str) -> bool:
    return len(state or "") >= 20


def _redirect_oauth_state_error(http, oauth_state_hint=""):
    redirect_state = _peek_oauth_state(oauth_state_hint) if oauth_state_hint else ""
    base = "/entry.html" if redirect_state == "entry" else "/summary.html"
    msg = urllib.parse.quote(
        "登录状态已失效，请回到原页面重新点企微登录后再扫码（不要连点、不要刷新二维码页后重扫旧码）"
    )
    http.send_response(302)
    http.send_header(
        "Set-Cookie",
        f"{OAUTH_STATE_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0",
    )
    http.send_header("Location", f"{base}?wecom_error={msg}")
    http.end_headers()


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
    mode = ((params.get("mode") or ["client"])[0] or "client").strip().lower()
    redirect = cfg.get("redirect_uri") or ""
    if mode == "qr":
        oauth_state = secrets.token_urlsafe(16)
        oauth_exp = time.time() + OAUTH_STATE_MAX_AGE
        _save_oauth_state(oauth_state, state, oauth_exp)
        state_token = _sign_session({
            "state": oauth_state,
            "redirect_state": state,
            "exp": oauth_exp,
        }, _session_secret(cfg))
        base = "https://open.work.weixin.qq.com/wwopen/sso/qrConnect"
        q = urllib.parse.urlencode({
            "appid": cfg["corp_id"],
            "agentid": cfg["agent_id"],
            "redirect_uri": redirect,
            "state": oauth_state,
        })
        _send_json_with_headers(http, {"success": True, "mode": "qr", "url": f"{base}?{q}"}, [
            (
                "Set-Cookie",
                f"{OAUTH_STATE_COOKIE}={urllib.parse.quote(state_token)}; Path=/; HttpOnly; SameSite=Lax; Max-Age={OAUTH_STATE_MAX_AGE}",
            )
        ])
        return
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
    http.send_json({"success": True, "mode": "client", "url": f"{base}?{q}#wechat_redirect"})


@register_route("GET", "/api/wecom/callback", requires_token=False)
def callback(http, params):
    code = (params.get("code") or [""])[0]
    state = (params.get("state") or [""])[0]
    cfg = _load_wecom()
    if not code:
        http.send_json({"success": False, "error": "missing code"}, status=400)
        return
    if not cfg:
        http.send_json({"success": False, "error": "wecom 未配置"}, status=503)
        return
    if _state_requires_oauth_cookie(state):
        redirect_state = _consume_oauth_state(state)
        if redirect_state:
            state = redirect_state
        else:
            state_token, state_payload = _oauth_state_payload(http, cfg)
            if not state_payload or state != state_payload.get("state"):
                _redirect_oauth_state_error(http, state)
                return
            state = state_payload.get("redirect_state") or "v3"
    try:
        userid = _userinfo_from_code(cfg, code)
        detail = _user_detail(cfg, userid)
        staff = _match_staff(userid, detail)
        platform_console = _is_platform_console_staff(staff)
        campuses = staff.get("campuses") or []
        if not campuses and staff.get("campus"):
            campuses = [staff.get("campus")]
        session_payload = {
            "userid": userid,
            "name": staff.get("name") or userid,
            "campus": staff.get("campus") or "",
            "campuses": campuses,
            "multi_campus": bool(staff.get("multi_campus")),
            "position": staff.get("position") or "",
            "unbound": bool(staff.get("unbound")),
            "platform_console": platform_console,
            "exp": time.time() + SESSION_MAX_AGE,
        }
        token = _sign_session(session_payload, _session_secret(cfg))
        http.send_response(302)
        _set_session_cookie(http, token)
        _clear_oauth_state_cookie(http)
        base = _redirect_after_login(staff, state)
        loc = base + ("?wecom_unbound=1" if staff.get("unbound") else "")
        http.send_header("Location", loc)
        http.end_headers()
    except Exception as e:
        base = "/entry.html" if state == "entry" else "/summary.html"
        err = urllib.parse.quote(str(e)[:240])
        loc = f"{base}?wecom_error={err}"
        http.send_response(302)
        _clear_oauth_state_cookie(http)
        http.send_header("Location", loc)
        http.end_headers()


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

def _session_from_cookie(http):
    cfg = _load_wecom() or {}
    cookie = http.headers.get("Cookie") or ""
    token = ""
    for part in cookie.split(";"):
        part = part.strip()
        if part.startswith(SESSION_COOKIE + "="):
            token = urllib.parse.unquote(part.split("=", 1)[1])
            break
    return _verify_session(token, _session_secret(cfg))


@register_route("GET", "/api/me")
def api_me(http, params):
    session = _session_from_cookie(http)
    name = ""
    source = "none"
    wecom_logged_in = False
    unbound = False

    if session:
        name = (session.get("name") or "").strip()
        wecom_logged_in = True
        source = "wecom_session"
        unbound = bool(session.get("unbound"))

    qv = (params.get("viewer") or [""])[0].strip()
    if qv and qv in PLATFORM_CONSOLE:
        if not name:
            name = qv
            source = "query"

    allowed = name in PLATFORM_CONSOLE if name else False
    platform_console = bool(session and session.get("platform_console")) or allowed

    http.send_json({
        "success": True,
        "viewer": {
            "name": name,
            "source": source,
            "wecom_logged_in": wecom_logged_in,
            "wecom_unbound": unbound,
            "xiaomai_allowed": allowed,
            "platform_console": platform_console,
        },
    })

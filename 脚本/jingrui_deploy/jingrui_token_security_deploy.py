#!/usr/bin/env python3
"""鲸锐日报 Token 安全改造 — 生产部署"""
import re
import shutil
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
HTML = BASE / "html"
STATIC = HTML / "static"
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

LEGACY_SESSION_PY = '''"""
Legacy access_token → httpOnly jr_session cookie（兼容期）。
"""
import secrets
import time
import urllib.parse

from route_table import register_route

SESSION_COOKIE = "jr_session"
SESSION_MAX_AGE = 30 * 24 * 3600
SESSION_STORE = {}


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
    rec = SESSION_STORE.get(sid)
    if not rec:
        return False
    if rec.get("expires", 0) < time.time():
        SESSION_STORE.pop(sid, None)
        return False
    return True


def _set_session_cookie(http, sid: str):
    http.send_header(
        "Set-Cookie",
        f"{SESSION_COOKIE}={urllib.parse.quote(sid)}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SESSION_MAX_AGE}",
    )


def _clear_session_cookie(http):
    http.send_header("Set-Cookie", f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0")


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
    SESSION_STORE[sid] = {"role": "hq", "expires": time.time() + SESSION_MAX_AGE}

    def _set(http_):
        _set_session_cookie(http_, sid)

    _send_json_cookie(http, {"success": True}, _set)


@register_route("POST", "/api/auth/logout", requires_token=False)
def auth_logout(http, body):
    sid = _cookie_token(http, SESSION_COOKIE)
    if sid:
        SESSION_STORE.pop(sid, None)

    def _clear(http_):
        _clear_session_cookie(http_)

    _send_json_cookie(http, {"success": True}, _clear)
'''

COMMON_JS = r'''/**
 * 鲸锐日报 V3 公共前端
 */
(function (global) {
  function esc(s) {
    if (s == null) return '';
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function apiUrl(path, params) {
    const u = new URL(path, location.origin);
    if (params) Object.entries(params).forEach(([k, v]) => {
      if (v != null && v !== '') u.searchParams.set(k, v);
    });
    return u.toString();
  }

  async function apiGet(path, params) {
    const r = await fetch(apiUrl(path, params), { credentials: 'include' });
    return r.json();
  }

  async function apiPost(path, body) {
    const r = await fetch(apiUrl(path), {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body || {}),
    });
    return r.json();
  }

  async function wecomSession() {
    return apiGet('/api/wecom/session');
  }

  function todayISO() {
    const d = new Date();
    const p = n => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
  }

  const JR = { esc, apiUrl, apiGet, apiPost, wecomSession, todayISO };
  JR.FETCH_TIMEOUT = 12000;

  JR.ensureSession = async function() {
    const params = new URLSearchParams(location.search);
    const urlToken = params.get('token');
    if (!urlToken) return;
    try {
      const r = await fetch('/api/auth/exchange', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ token: urlToken }),
      });
      const d = await r.json();
      if (!d.success) throw new Error(d.error || 'exchange failed');
      try { localStorage.removeItem('jingrui_report_token'); } catch (e) {}
      params.delete('token');
      const clean = params.toString();
      history.replaceState({}, '', location.pathname + (clean ? '?' + clean : '') + location.hash);
    } catch (e) {
      JR.reportError('ensureSession:exchange', e);
    }
  };

  JR.fetchJSON = async function(path) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), JR.FETCH_TIMEOUT);
    try {
      const r = await fetch(path.startsWith('http') ? path : apiUrl(path), {
        signal: ctrl.signal,
        credentials: 'include',
      });
      clearTimeout(timer);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return await r.json();
    } catch (e) {
      clearTimeout(timer);
      if (e.name === 'AbortError') throw new Error('请求超时，请检查网络');
      throw e;
    }
  };

  JR.reportError = function(context, err) {
    console.error('[JR Error]', context, err);
  };

  JR.pad2 = function(n) { return String(n).padStart(2, '0'); };
  JR.isoDate = function(d) {
    return d.getFullYear() + '-' + JR.pad2(d.getMonth()+1) + '-' + JR.pad2(d.getDate());
  };
  JR.weekdayCN = function(d) { return ['日','一','二','三','四','五','六'][d.getDay()]; };

  JR.toast = function(msg, ok) {
    let el = document.getElementById('jr-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'jr-toast';
      el.style.cssText = 'position:fixed;top:16px;left:50%;transform:translateX(-50%);padding:10px 18px;border-radius:999px;color:#fff;font-size:13px;font-weight:500;z-index:200;opacity:0;transition:opacity .18s;max-width:calc(100vw - 28px);box-shadow:0 10px 30px rgba(15,23,42,.18);';
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.style.background = ok ? 'oklch(58% 0.15 155)' : 'oklch(58% 0.20 25)';
    el.style.opacity = '1';
    clearTimeout(JR._toastTimer);
    JR._toastTimer = setTimeout(() => { el.style.opacity = '0'; }, 2400);
  };

  global.JR = JR;
})(typeof window !== 'undefined' ? window : globalThis);
'''


def backup(p: Path):
    if p.exists():
        shutil.copy2(p, p.with_suffix(p.suffix + f".bak.token_sec_{STAMP}"))


def patch_app_token_ok():
    path = BASE / "app.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    old = '''    def token_ok(self):
        token = self.cfg.get("access_token", "")
        if not token:
            return True
        if self.headers.get("Authorization", "") == f"Bearer {token}":
            return True
        params = parse_qs(urlparse(self.path).query)
        return params.get("token", [""])[0] == token'''
    new = '''    def token_ok(self):
        token = self.cfg.get("access_token", "")
        if not token:
            return True
        if self.headers.get("Authorization", "") == f"Bearer {token}":
            return True
        try:
            from routes.legacy_session import legacy_session_ok
            if legacy_session_ok(self):
                return True
        except Exception:
            pass
        if self.wecom_session():
            return True
        params = parse_qs(urlparse(self.path).query)
        return params.get("token", [""])[0] == token'''
    if old not in text:
        raise RuntimeError("token_ok block not found in app.py")
    path.write_text(text.replace(old, new), encoding="utf-8")


def patch_routes_init():
    path = BASE / "routes" / "__init__.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    if "legacy_session" not in text:
        text = text.replace(
            "from . import auth  # noqa: F401",
            "from . import auth  # noqa: F401\nfrom . import legacy_session  # noqa: F401  # jr_session cookie",
        )
        path.write_text(text, encoding="utf-8")


def patch_report_pages(name: str):
    path = HTML / name
    backup(path)
    text = path.read_text(encoding="utf-8")

    text = re.sub(r"\nconst API_TOKEN\s*=\s*['\"]jingrui2026@report['\"];\n?", "\n", text)
    text = re.sub(r"\nconst API_TOKEN='jingrui2026@report';\n?", "\n", text)

    if "__jrReady" not in text:
        text = text.replace(
            "const API_SERVER = window.location.origin;",
            "const API_SERVER = window.location.origin;\nconst __jrReady = JR.ensureSession();",
            1,
        )
        text = text.replace(
            "const API_SERVER=window.location.origin;",
            "const API_SERVER=window.location.origin;\nconst __jrReady=JR.ensureSession();",
            1,
        )

    # fetchWithTimeout: await session + credentials
    text = re.sub(
        r"async function fetchWithTimeout\(url,options=\{\}\)\{const c=new AbortController\(\);",
        "async function fetchWithTimeout(url,options={}){await __jrReady;const c=new AbortController();",
        text,
    )
    text = re.sub(
        r"async function fetchWithTimeout\(url, options = \{\}\) \{",
        "async function fetchWithTimeout(url, options = {}) {\n    await __jrReady;",
        text,
    )
    text = re.sub(
        r"const r=await fetch\(url,\{\.\.\.options,signal:c\.signal\}\)",
        "const r=await fetch(url,{...options,signal:c.signal,credentials:'include'})",
        text,
    )
    text = re.sub(
        r"const r = await fetch\(url, \{\.\.\.options, signal: c\.signal\}\)",
        "const r = await fetch(url, {...options, signal: c.signal, credentials: 'include'})",
        text,
    )

    # Remove token query params from URLs
    text = text.replace("?token=${encodeURIComponent(API_TOKEN)}", "")
    text = text.replace("&token=${encodeURIComponent(API_TOKEN)}", "")
    text = text.replace("&token=${API_TOKEN}", "")
    text = text.replace("?token=${API_TOKEN}", "")
    text = text.replace("/entry.html?token=${encodeURIComponent(API_TOKEN)}", "/entry.html")
    text = text.replace("?token=' + encodeURIComponent(API_TOKEN)", "")

    # salary preview bare fetch
    text = re.sub(
        r"const r = await fetch\(`\$\{API_SERVER\}/api/salary/preview\?name=\$\{encodeURIComponent\(name\)\}&campus=\$\{encodeURIComponent\(campus\)\}&month=\$\{month\}&token=\$\{API_TOKEN\}`\)",
        "const r = await fetch(`${API_SERVER}/api/salary/preview?name=${encodeURIComponent(name)}&campus=${encodeURIComponent(campus)}&month=${month}`,{credentials:'include'})",
        text,
    )
    text = re.sub(
        r"const r=await fetch\(`\$\{API_SERVER\}/api/salary/preview\?name=\$\{encodeURIComponent\(name\)\}&campus=\$\{encodeURIComponent\(campus\)\}&month=\$\{month\}&token=\$\{API_TOKEN\}`\)",
        "const r=await fetch(`${API_SERVER}/api/salary/preview?name=${encodeURIComponent(name)}&campus=${encodeURIComponent(campus)}&month=${month}`,{credentials:'include'})",
        text,
    )

    # submitData POST
    text = text.replace(
        "async function submitData(payload){const r=await fetchWithTimeout(`${API_SERVER}/api/submit`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})",
        "async function submitData(payload){const r=await fetchWithTimeout(`${API_SERVER}/api/submit`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),credentials:'include'})",
    )

    # report_goal_widget
    text = text.replace(
        "s.src = '/report_goal_widget.js?v=20260604_g1&token=' + encodeURIComponent(API_TOKEN);",
        "s.src = '/report_goal_widget.js?v=20260604_g1';",
    )
    text = re.sub(r"\s*token: API_TOKEN,\n", "\n", text)

    # coach report-one
    text = text.replace(
        "&type=coach&token=${encodeURIComponent(API_TOKEN)}",
        "&type=coach",
    )

    path.write_text(text, encoding="utf-8")


def patch_entry():
    path = HTML / "entry.html"
    backup(path)
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\nconst API_TOKEN = 'jingrui2026@report';\n", "\n", text)
    if "__jrReady" not in text:
        text = text.replace(
            "const API_SERVER = window.location.origin;",
            "const API_SERVER = window.location.origin;\nconst __jrReady = JR.ensureSession();",
        )
    old_fetch = """async function fetchJSON(path) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), FETCH_TIMEOUT);
  try {
    const sep = path.includes('?') ? '&' : '?';
    const url = API_SERVER + path + sep + 'token=' + encodeURIComponent(API_TOKEN);
    const r = await fetch(url, { signal: ctrl.signal });
    clearTimeout(timer);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return await r.json();
  } catch (e) {
    clearTimeout(timer);
    throw e;
  }
}"""
    new_fetch = """async function fetchJSON(path) {
  await __jrReady;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), FETCH_TIMEOUT);
  try {
    const r = await fetch(API_SERVER + path, { signal: ctrl.signal, credentials: 'include' });
    clearTimeout(timer);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return await r.json();
  } catch (e) {
    clearTimeout(timer);
    throw e;
  }
}"""
    if old_fetch in text:
        text = text.replace(old_fetch, new_fetch)
    text = text.replace('href="${c.page}?token=${encodeURIComponent(API_TOKEN)}"', 'href="${c.page}"')
    path.write_text(text, encoding="utf-8")


def patch_summary():
    path = HTML / "summary.html"
    backup(path)
    text = path.read_text(encoding="utf-8")

    if "/static/common.js" not in text:
        text = text.replace(
            "<script>\n(function(){",
            '<script src="/static/common.js"></script>\n<script>\n(async function(){',
            1,
        )
    else:
        text = text.replace("(function(){", "(async function(){", 1)

    # Remove token block
    text = re.sub(
        r"  const token = new URLSearchParams\(location\.search\)\.get\('token'\) \|\| localStorage\.getItem\('jingrui_report_token'\) \|\| 'jingrui2026@report';\n"
        r"  localStorage\.setItem\('jingrui_report_token', token\);\n",
        "  await JR.ensureSession();\n",
        text,
    )

    text = text.replace(
        "const frameQuery = () => `token=${encodeURIComponent(token)}&embed=1&console_mode=${me.platform_console ? 'rw' : 'ro'}`;",
        "const frameQuery = () => `embed=1&console_mode=${me.platform_console ? 'rw' : 'ro'}`;",
    )
    text = text.replace(
        "brandLogo.src = `/jingrui-logo-primary.png?token=${encodeURIComponent(token)}`;",
        "brandLogo.src = `/jingrui-logo-primary.png`;",
    )
    text = text.replace(
        "const r = await fetch(`/api/me?token=${encodeURIComponent(token)}`, { credentials: 'include' });",
        "const r = await fetch('/api/me', { credentials: 'include' });",
    )

    old_token_api = """  function tokenApi(path, params) {
    const qs = new URLSearchParams(params || {});
    qs.set('token', token);
    return `${path}?${qs.toString()}`;
  }"""
    new_token_api = """  function tokenApi(path, params) {
    const qs = new URLSearchParams(params || {});
    const q = qs.toString();
    return q ? `${path}?${q}` : path;
  }"""
    text = text.replace(old_token_api, new_token_api)

    text = text.replace(
        "fetch(tokenApi('/api/salary/precheck', { month }), { cache: 'no-store' }),",
        "fetch(tokenApi('/api/salary/precheck', { month }), { cache: 'no-store', credentials: 'include' }),",
    )
    text = text.replace(
        "fetch(tokenApi('/api/quality/progress', { month, salary_blocking: '1' }), { cache: 'no-store' }),",
        "fetch(tokenApi('/api/quality/progress', { month, salary_blocking: '1' }), { cache: 'no-store', credentials: 'include' }),",
    )
    text = text.replace(
        "fetch(tokenApi('/api/target/month-lock', { month }), { cache: 'no-store' }),",
        "fetch(tokenApi('/api/target/month-lock', { month }), { cache: 'no-store', credentials: 'include' }),",
    )

    text = text.replace(
        "<span>token 已校验 · v2.6 企微登录门</span>",
        "<span>Session 鉴权 · v2.7 企微登录门</span>",
    )

    # close async IIFE - find })(); at end of main script
    if not text.rstrip().endswith("})();"):
        pass
    path.write_text(text, encoding="utf-8")


def patch_report_goal_widget():
    path = HTML / "report_goal_widget.js"
    backup(path)
    text = path.read_text(encoding="utf-8")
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
    text = re.sub(
        r"await fetch\(this\._api\(([^)]+)\)\)",
        r"await fetch(this._api(\1), { credentials: 'include' })",
        text,
    )
    path.write_text(text, encoding="utf-8")


def patch_attendance():
    path = HTML / "attendance.html"
    backup(path)
    text = path.read_text(encoding="utf-8")
    if "__jrReady" not in text:
        text = text.replace(
            "(function(){",
            "(async function(){ await JR.ensureSession();",
            1,
        )
    path.write_text(text, encoding="utf-8")


def main():
    # Backend
    ls = BASE / "routes" / "legacy_session.py"
    backup(ls)
    ls.write_text(LEGACY_SESSION_PY, encoding="utf-8")
    patch_routes_init()
    patch_app_token_ok()

    # common.js
    for p in (STATIC / "common.js", HTML / "common.js"):
        if p.parent.exists():
            backup(p)
            p.write_text(COMMON_JS, encoding="utf-8")

    patch_entry()
    for name in ("principal.html", "coach.html", "consult.html"):
        patch_report_pages(name)
    patch_summary()
    patch_attendance()
    patch_report_goal_widget()

    print("OK token security deploy", STAMP)


if __name__ == "__main__":
    main()

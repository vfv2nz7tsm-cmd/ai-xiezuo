#!/usr/bin/env python3
"""鲸锐日报 Token 阶段一：删 URL token 兼容，保留 exchange → jr_session。"""
from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
HTML = BASE / "html"
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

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
      try {
        localStorage.removeItem('jingrui_report_token');
        localStorage.removeItem('jr_compat_token');
      } catch (e) {}
      const probe = await fetch(apiUrl('/api/roster'), { credentials: 'include' });
      if (probe.ok) {
        params.delete('token');
        const clean = params.toString();
        history.replaceState({}, '', location.pathname + (clean ? '?' + clean : '') + location.hash);
      }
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


def backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, str(path) + f".bak.token_phase1_{STAMP}")


def write_common_js() -> None:
    for rel in ("html/static/common.js", "html/common.js"):
        p = BASE / rel
        backup(p)
        p.write_text(COMMON_JS, encoding="utf-8")
        print("wrote", p)


def patch_app_py() -> None:
    path = BASE / "app.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    old_ok = """        if self.wecom_session():
            return True
        params = parse_qs(urlparse(self.path).query)
        return params.get("token", [""])[0] == token"""
    new_ok = """        if self.wecom_session():
            return True
        return False"""
    if old_ok not in text:
        raise RuntimeError("token_ok URL branch not found")
    text = text.replace(old_ok, new_ok)

    old_meta = """        auth = self.headers.get("Authorization", "")
        params = parse_qs(urlparse(self.path).query)
        token_present = bool(auth or params.get("token", [""])[0])
        return {
            "ip": self.client_address[0] if self.client_address else "",
            "user_agent": self.headers.get("User-Agent", ""),
            "actor_source": "legacy_token" if token_present else "public_or_unknown",
            "meta": {
                "method": self.command,
                "path": urlparse(self.path).path,
                "token_present": token_present,
            },
        }"""
    new_meta = """        auth = self.headers.get("Authorization", "")
        expected = (self.cfg.get("access_token") or "").strip()
        bearer_ok = bool(expected and auth == f"Bearer {expected}")
        return {
            "ip": self.client_address[0] if self.client_address else "",
            "user_agent": self.headers.get("User-Agent", ""),
            "actor_source": "access_token_header" if bearer_ok else "public_or_unknown",
            "meta": {
                "method": self.command,
                "path": urlparse(self.path).path,
                "bearer_present": bearer_ok,
            },
        }"""
    if old_meta not in text:
        raise RuntimeError("request_meta block not found")
    text = text.replace(old_meta, new_meta)
    path.write_text(text, encoding="utf-8")
    print("patched app.py")


def patch_navigation_py() -> None:
    path = BASE / "routes" / "navigation.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    old = """def navigation_me(http, params):
    session = http.wecom_session() or {}
    legacy_token = False
    try:
        legacy_token = bool(http.token_ok())
    except Exception:
        legacy_token = False

    name = _norm(session.get("name"))
    campus = _norm(session.get("campus"))
    campuses = session.get("campuses") or []
    position = _norm(session.get("position"))
    platform_console = bool(session.get("platform_console"))

    if not session and legacy_token:
        role_kind = "hq"
        platform_console = True
    else:
        role_kind = _infer_role_kind(name, position, campus, campuses, platform_console)

    xiaomai_allowed = bool(session.get("xiaomai_allowed")) or name in PLATFORM_CONSOLE or legacy_token
    allowed_keys = ROLE_ENTRIES.get(role_kind, ROLE_ENTRIES["unknown"])

    http.send_json({
        "success": True,
        "role_kind": role_kind,
        "platform_console": platform_console,
        "legacy_token": legacy_token,
        "name": name,
        "campus": campus,
        "campuses": campuses,
        "position": position,
        "xiaomai_allowed": xiaomai_allowed,
        "visible_entries": _visible_entries(allowed_keys, xiaomai_allowed),
    })"""
    new = """def navigation_me(http, params):
    session = http.wecom_session() or {}

    name = _norm(session.get("name"))
    campus = _norm(session.get("campus"))
    campuses = session.get("campuses") or []
    position = _norm(session.get("position"))
    platform_console = bool(session.get("platform_console"))
    role_kind = _infer_role_kind(name, position, campus, campuses, platform_console)

    xiaomai_allowed = bool(session.get("xiaomai_allowed")) or name in PLATFORM_CONSOLE
    allowed_keys = ROLE_ENTRIES.get(role_kind, ROLE_ENTRIES["unknown"])

    http.send_json({
        "success": True,
        "role_kind": role_kind,
        "platform_console": platform_console,
        "name": name,
        "campus": campus,
        "campuses": campuses,
        "position": position,
        "xiaomai_allowed": xiaomai_allowed,
        "visible_entries": _visible_entries(allowed_keys, xiaomai_allowed),
    })"""
    if old not in text:
        raise RuntimeError("navigation_me block not found")
    path.write_text(text.replace(old, new), encoding="utf-8")
    print("patched navigation.py")


def patch_salary_py() -> None:
    path = BASE / "routes" / "salary.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        'actor_source = "wecom_session" if session else "legacy_token"',
        'actor_source = "wecom_session" if session else "public_or_unknown"',
    )
    text = text.replace(
        'return ("", "legacy_token")',
        'return ("", "public_or_unknown")',
    )
    path.write_text(text, encoding="utf-8")
    print("patched salary.py")


def patch_target_governance_py() -> None:
    path = BASE / "routes" / "target_governance.py"
    backup(path)
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        'actor_source = "legacy_token"',
        'actor_source = "public_or_unknown"',
    )
    path.write_text(text, encoding="utf-8")
    print("patched target_governance.py")


TOKEN_BLOCK_RE = re.compile(
    r"\n\s*const TOKEN = new URLSearchParams\(location\.search\)\.get\('token'\)\s*"
    r"(?:\|\|\s*localStorage\.getItem\('jingrui_report_token'\)\s*)?"
    r"(?:\|\|\s*'jingrui2026@report'\s*)?;?\s*"
    r"(?:\n\s*localStorage\.setItem\('jingrui_report_token', TOKEN\);\s*)?",
    re.MULTILINE,
)

API_TOKEN_BLOCK_RE = re.compile(
    r"\n\s*const API_TOKEN = new URLSearchParams\(location\.search\)\.get\('token'\)\s*"
    r"\|\|\s*localStorage\.getItem\('jingrui_report_token'\)\s*"
    r"\|\|\s*'jingrui2026@report';\s*"
    r"\n\s*localStorage\.setItem\('jingrui_report_token', API_TOKEN\);\s*",
    re.MULTILINE,
)

QS_API_HELPER_RE = re.compile(
    r"\n\s*const qs = \(\) => `token=\$\{encodeURIComponent\(TOKEN\)\}`;\s*"
    r"\n\s*const api = path => `\$\{path\}\$\{path\.includes\('\?'\) \? '&' : '\?'\}\$\{qs\(\)\}`;\s*",
    re.MULTILINE,
)

QS_API_HELPER_API_RE = re.compile(
    r"\n\s*const qs = \(\) => `token=\$\{encodeURIComponent\(TOKEN\)\}`;\s*"
    r"\n\s*const api = path => `/api\$\{path\}\$\{path\.includes\('\?'\) \? '&' : '\?'\}\$\{qs\(\)\}`;\s*",
    re.MULTILINE,
)


def patch_content_html(path: Path) -> None:
    backup(path)
    text = path.read_text(encoding="utf-8")
    orig = text

    text = TOKEN_BLOCK_RE.sub("\n", text)
    text = API_TOKEN_BLOCK_RE.sub("\n", text)
    text = QS_API_HELPER_RE.sub(
        "\n  const api = path => path;\n",
        text,
    )
    text = QS_API_HELPER_API_RE.sub(
        "\n  const api = path => `/api${path}`;\n",
        text,
    )

  # quality_center one-liner
    text = re.sub(
        r"const TOKEN = new URLSearchParams\(location\.search\)\.get\('token'\) \|\| localStorage\.getItem\('jingrui_report_token'\) \|\| 'jingrui2026@report';\s*"
        r"localStorage\.setItem\('jingrui_report_token', TOKEN\);\s*",
        "",
        text,
    )
    text = re.sub(
        r"function api\(path, params = \{\}\) \{ const u = new URL\(path, location\.origin\); u\.searchParams\.set\('token', TOKEN\); "
        r"Object\.entries\(params\)\.forEach\(\(\[k,v\]\) => \{ if \(v !== undefined && v !== null && v !== ''\) u\.searchParams\.set\(k, v\); \}\); return u\.toString\(\); \}",
        "function api(path, params = {}) { const u = new URL(path, location.origin); Object.entries(params).forEach(([k,v]) => { if (v !== undefined && v !== null && v !== '') u.searchParams.set(k, v); }); return u.toString(); }",
        text,
    )

    text = re.sub(
        r"const TOKEN = new URLSearchParams\(location\.search\)\.get\('token'\) \|\| 'jingrui2026@report';\s*",
        "",
        text,
    )

    text = re.sub(
        r"\?token=\$\{encodeURIComponent\(TOKEN\)\}",
        "",
        text,
    )
    text = re.sub(
        r"&token=\$\{encodeURIComponent\(TOKEN\)\}",
        "",
        text,
    )
    text = re.sub(
        r"\?token=\$\{encodeURIComponent\(API_TOKEN\)\}",
        "",
        text,
    )
    text = re.sub(
        r"&token=\$\{encodeURIComponent\(API_TOKEN\)\}",
        "",
        text,
    )

    text = re.sub(
        r"await fetch\(`/api/admin/config\?token=\$\{encodeURIComponent\(TOKEN\)\}`",
        "await fetch(`/api/admin/config`",
        text,
    )

    text = re.sub(
        r"fetch\(`/api/admin/config\?token=\$\{encodeURIComponent\(TOKEN\)\}`",
        "fetch(`/api/admin/config`",
        text,
    )

    text = re.sub(
        r"fetch\(`\$\{path\}\$\{sep\}token=\$\{encodeURIComponent\(TOKEN\)\}`",
        "fetch(`${path}`",
        text,
    )

    text = re.sub(
        r"return `/admin_config_content\.html\?token=\$\{encodeURIComponent\(TOKEN\)\}",
        "return `/admin_config_content.html",
        text,
    )

    text = re.sub(
        r"headers:\s*\{\s*'Authorization':\s*'Bearer jingrui2026@report'\s*\}",
        "credentials: 'include'",
        text,
    )

    # ensure fetch with credentials for common patterns missing it
    text = re.sub(
        r"fetch\((`/api/[^`]+`), \{ cache: 'no-store' \}\)",
        r"fetch(\1, { cache: 'no-store', credentials: 'include' })",
        text,
    )
    text = re.sub(
        r"fetch\((`/api/[^`]+`)\)",
        r"fetch(\1, { credentials: 'include' })",
        text,
    )

    if text != orig:
        path.write_text(text, encoding="utf-8")
        print("patched", path)


def patch_wrapper_redirect(path: Path, hash_frag: str) -> None:
    backup(path)
    text = path.read_text(encoding="utf-8")
    old = re.compile(
        r"const token = new URLSearchParams\(location\.search\)\.get\('token'\) \|\| "
        r"localStorage\.getItem\('jingrui_report_token'\) \|\| 'jingrui2026@report';\s*"
        r"location\.replace\(`/summary\.html\?token=\$\{encodeURIComponent\(token\)\}#"
        + re.escape(hash_frag) + r"`\);"
    )
    new = f"const qs = location.search || '';\n  location.replace(`/summary.html${{qs}}#{hash_frag}`);"
    text, n = old.subn(new, text)
    if n != 1:
        raise RuntimeError(f"wrapper redirect not patched: {path}")
    path.write_text(text, encoding="utf-8")
    print("patched", path)


def patch_entry_html() -> None:
    path = HTML / "entry.html"
    backup(path)
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        """    const ct = (typeof JR !== 'undefined' && JR.compatToken) ? JR.compatToken() : '';
    if (ct) url += (url.includes('?') ? '&' : '?') + 'token=' + encodeURIComponent(ct);""",
        "",
    )
    path.write_text(text, encoding="utf-8")
    print("patched entry.html")


def patch_coach_html() -> None:
    path = HTML / "coach.html"
    backup(path)
    text = path.read_text(encoding="utf-8")
    old_fn = """function apiUrlWithCompat(path) {
  const t = (typeof JR !== 'undefined' && JR.compatToken) ? JR.compatToken() : '';
  if (!t) return path;
  const sep = path.includes('?') ? '&' : '?';
  return path + sep + 'token=' + encodeURIComponent(t);
}"""
    text = text.replace(old_fn + "\n", "")
    text = text.replace("apiUrlWithCompat(url)", "url")
    text = text.replace("apiUrlWithCompat(`${API_SERVER}/api/submit`)", "`${API_SERVER}/api/submit`")
    path.write_text(text, encoding="utf-8")
    print("patched coach.html")


def patch_consult_principal() -> None:
    for name in ("consult.html", "principal.html"):
        path = HTML / name
        backup(path)
        text = path.read_text(encoding="utf-8")
        text = re.sub(
            r"function apiUrlWithCompat\(path\)\{const t=\(typeof JR!=='undefined'&&JR\.compatToken\)\?JR\.compatToken\(\):'';if\(!t\)return path;const sep=path\.includes\('\?'\)\?'&':'\?';return path\+sep\+'token='\+encodeURIComponent\(t\);\}\n?",
            "",
            text,
        )
        text = text.replace("apiUrlWithCompat(url)", "url")
        path.write_text(text, encoding="utf-8")
        print("patched", name)


def patch_console_html() -> None:
    path = HTML / "console.html"
    backup(path)
    text = path.read_text(encoding="utf-8")
    text = text.replace("      var token = params.get('token');\n", "")
    text = text.replace("      if (token) target.searchParams.set('token', token);\n", "")
    text = text.replace("        if (token) navTarget.searchParams.set('token', token);\n", "")
    text = text.replace("      if (token) navApi.searchParams.set('token', token);\n\n", "")
    path.write_text(text, encoding="utf-8")
    print("patched console.html")


def patch_summary_html() -> None:
    path = HTML / "summary.html"
    backup(path)
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        "    return !!new URLSearchParams(location.search).get('token');\n",
        "    return false;\n",
    )
    path.write_text(text, encoding="utf-8")
    print("patched summary.html")


CONTENT_FILES = [
    "admin_config_content.html",
    "admin_config_content_new.html",
    "ops_dashboard_content.html",
    "ops_dashboard_content_new.html",
    "xiaomai_dashboard_content.html",
    "xiaomai_dashboard_content_new.html",
    "summary_report.html",
    "quality_center_content.html",
    "salary_content.html",
    "month_end_sop_content.html",
    "tomorrow_actions_content.html",
    "person_summary.html",
]


def main() -> None:
    write_common_js()
    patch_app_py()
    patch_navigation_py()
    patch_salary_py()
    patch_target_governance_py()
    patch_entry_html()
    patch_coach_html()
    patch_consult_principal()
    patch_console_html()
    patch_summary_html()
    patch_wrapper_redirect(HTML / "admin_config.html", "config")
    patch_wrapper_redirect(HTML / "ops_dashboard.html", "ops")
    patch_wrapper_redirect(HTML / "xiaomai_dashboard.html", "xiaomai")
    for name in CONTENT_FILES:
        patch_content_html(HTML / name)
    print("phase1 deploy complete, stamp=", STAMP)


if __name__ == "__main__":
    main()

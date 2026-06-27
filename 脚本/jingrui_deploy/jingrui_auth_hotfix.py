#!/usr/bin/env python3
"""热修复：coach __jrReady + Cookie 兼容 token 回退"""
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
STAMP = __import__("datetime").datetime.now().strftime("%Y%m%d_%H%M%S")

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

  function compatToken() {
    try {
      const q = new URLSearchParams(location.search).get('token');
      if (q) {
        sessionStorage.setItem('jr_compat_token', q);
        return q;
      }
      return sessionStorage.getItem('jr_compat_token') || '';
    } catch (e) {
      return '';
    }
  }

  function apiUrl(path, params) {
    const u = new URL(path, location.origin);
    const t = compatToken();
    if (t) u.searchParams.set('token', t);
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

  const JR = { esc, apiUrl, apiGet, apiPost, wecomSession, todayISO, compatToken };
  JR.FETCH_TIMEOUT = 12000;

  JR.ensureSession = async function() {
    const params = new URLSearchParams(location.search);
    const urlToken = params.get('token');
    if (urlToken) {
      try { sessionStorage.setItem('jr_compat_token', urlToken); } catch (e) {}
    }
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
      const probe = await fetch(apiUrl('/api/roster'), { credentials: 'include' });
      if (probe.ok) {
        try { sessionStorage.removeItem('jr_compat_token'); } catch (e) {}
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


def patch_coach():
    path = BASE / "html" / "coach.html"
    text = path.read_text(encoding="utf-8")
    if "const __jrReady" not in text:
        text = text.replace(
            "const API_SERVER = CANONICAL_ORIGIN;",
            "const API_SERVER = CANONICAL_ORIGIN;\nconst __jrReady = JR.ensureSession();",
            1,
        )
    old = "const response = await fetch(url, {...options, signal: controller.signal});"
    new = "const response = await fetch(url, {...options, signal: controller.signal, credentials: 'include'});"
    if old in text:
        text = text.replace(old, new)
    # append compat token to absolute API URLs without query token
    if "compatToken" not in text and "function apiUrlWithCompat" not in text:
        helper = """
function apiUrlWithCompat(path) {
  const t = (typeof JR !== 'undefined' && JR.compatToken) ? JR.compatToken() : '';
  if (!t) return path;
  const sep = path.includes('?') ? '&' : '?';
  return path + sep + 'token=' + encodeURIComponent(t);
}
"""
        text = text.replace(
            "async function fetchWithTimeout(url, options = {}) {",
            helper + "\nasync function fetchWithTimeout(url, options = {}) {",
            1,
        )
        text = text.replace(
            "const response = await fetch(url, {...options, signal: controller.signal, credentials: 'include'});",
            "const response = await fetch(apiUrlWithCompat(url), {...options, signal: controller.signal, credentials: 'include'});",
        )
    path.write_text(text, encoding="utf-8")
    print("patched coach.html")


def patch_principal_consult():
    for name in ("principal.html", "consult.html"):
        path = BASE / "html" / name
        text = path.read_text(encoding="utf-8")
        if "apiUrlWithCompat" in text:
            continue
        helper = """
function apiUrlWithCompat(path){const t=(typeof JR!=='undefined'&&JR.compatToken)?JR.compatToken():'';if(!t)return path;const sep=path.includes('?')?'&':'?';return path+sep+'token='+encodeURIComponent(t);}
"""
        text = text.replace(
            "async function fetchWithTimeout(url,options={}){await __jrReady;",
            helper + "async function fetchWithTimeout(url,options={}){await __jrReady;",
            1,
        )
        text = text.replace(
            "const r=await fetch(url,{...options,signal:c.signal,credentials:'include'});",
            "const r=await fetch(apiUrlWithCompat(url),{...options,signal:c.signal,credentials:'include'});",
        )
        path.write_text(text, encoding="utf-8")
        print("patched", name)


def main():
    import shutil
    for p in [BASE / "html/static/common.js", BASE / "html/common.js"]:
        if p.exists():
            shutil.copy2(p, p.with_suffix(p.suffix + f".bak.hotfix_{STAMP}"))
    (BASE / "html/static/common.js").write_text(COMMON_JS, encoding="utf-8")
    if (BASE / "html/common.js").exists():
        (BASE / "html/common.js").write_text(COMMON_JS, encoding="utf-8")

    coach = BASE / "html/coach.html"
    shutil.copy2(coach, coach.with_suffix(f".html.bak.hotfix_{STAMP}"))
    patch_coach()
    patch_principal_consult()
    print("OK hotfix", STAMP)


if __name__ == "__main__":
    main()

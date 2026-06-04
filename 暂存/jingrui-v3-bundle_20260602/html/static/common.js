/**
 * 鲸锐日报 V3 公共前端（暂存 → 上线时复制到 /opt/jingrui-daily-v2/html/static/common.js）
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

  function getToken() {
    const q = new URLSearchParams(location.search).get('token');
    if (q) {
      try { localStorage.setItem('jingrui_report_token', q); } catch (e) {}
      return q;
    }
    try { return localStorage.getItem('jingrui_report_token') || ''; } catch (e) { return ''; }
  }

  function apiUrl(path, params) {
    const u = new URL(path, location.origin);
    const token = getToken();
    if (token) u.searchParams.set('token', token);
    if (params) Object.entries(params).forEach(([k, v]) => {
      if (v != null && v !== '') u.searchParams.set(k, v);
    });
    return u.toString();
  }

  async function apiGet(path, params) {
    const r = await fetch(apiUrl(path, params), { credentials: 'same-origin' });
    return r.json();
  }

  async function apiPost(path, body) {
    const r = await fetch(apiUrl(path), {
      method: 'POST',
      credentials: 'same-origin',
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

  global.JR = { esc, getToken, apiUrl, apiGet, apiPost, wecomSession, todayISO };
})(typeof window !== 'undefined' ? window : globalThis);

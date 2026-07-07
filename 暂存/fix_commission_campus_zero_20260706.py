#!/usr/bin/env python3
"""Fix commission report showing 0 staff when principal switches campus."""
from pathlib import Path

P = Path("/opt/jingrui-daily-v2/html/commission_report.html")
t = P.read_text(encoding="utf-8")

OLD_SAVE_LOAD = """  function saveLocal() {
    try {
      localStorage.setItem('jr_commission_full_v1', JSON.stringify({
        month: $('month').value, staffRows, principalRows,
      }));
    } catch (e) {}
  }
  function loadLocal() {
    try {
      const o = JSON.parse(localStorage.getItem('jr_commission_full_v1') || 'null');
      if (!o) return;
      if (o.month) $('month').value = o.month;
      if (o.staffRows?.length) staffRows = o.staffRows;
      if (o.principalRows?.length) principalRows = o.principalRows;
    } catch (e) {}
  }"""

NEW_SAVE_LOAD = """  function localStoreKey() {
    return lockedCampus ? `jr_commission_full_v1:${lockedCampus}` : 'jr_commission_full_v1';
  }

  function campusStaffCount(campus) {
    if (!campus) return staffRows.length;
    return staffRows.filter(r => r.campus === campus).length;
  }

  function saveLocal() {
    try {
      if (!lockedCampus) return;
      localStorage.setItem(localStoreKey(), JSON.stringify({
        month: $('month').value, campus: lockedCampus, staffRows, principalRows,
      }));
    } catch (e) {}
  }
  function loadLocal() {
    try {
      const key = localStoreKey();
      let raw = localStorage.getItem(key);
      if (!raw && lockedCampus) {
        const legacy = JSON.parse(localStorage.getItem('jr_commission_full_v1') || 'null');
        if (legacy && legacy.campus === lockedCampus) raw = JSON.stringify(legacy);
      }
      const o = JSON.parse(raw || 'null');
      if (!o) return;
      if (lockedCampus && o.campus && o.campus !== lockedCampus) return;
      if (o.month) $('month').value = o.month;
      if (o.staffRows?.length) staffRows = o.staffRows;
      if (o.principalRows?.length) principalRows = o.principalRows;
    } catch (e) {}
  }"""

OLD_LOAD_ROSTER = """  async function loadRoster() {
    if (!lockedCampus) { alert('请先确认校长身份（从 entry 进入）'); return; }
    try {
      roster = await (await fetch('/api/roster')).json();
      const campuses = Object.keys(roster).sort();
      $('campusFilter').innerHTML = '<option value="">全部校区</option>' + campuses.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
      if (!document.getElementById('campusList')) {
        const dl = document.createElement('datalist'); dl.id = 'campusList';
        document.body.appendChild(dl);
      }
      document.getElementById('campusList').innerHTML = campuses.map(c => `<option value="${esc(c)}">`).join('');
      staffRows = []; principalRows = [];
      const campus = lockedCampus;
      (roster[campus] || []).forEach(p => {
        if (p.need_report === false) return;
        const role = inferRole(p);
        if (role === 'principal') {
          principalRows.push({ campus, name: p.name, target:'', campus_rev:'', campus_refund:'', personal_rev:'', personal_refund:'' });
        } else {
          staffRows.push({ campus, name: p.name, role, level:'', base:'', new_sign:'', renew:'', refund:'', full:'', half:'', consume:'', target:'', zone_consume:'' });
        }
      });
      if (!principalRows.length) {
        principalRows.push({ campus, name: identity.name, target:'', campus_rev:'', campus_refund:'', personal_rev:'', personal_refund:'' });
      }
      render();
    } catch (e) { alert('花名册加载失败'); }
  }"""

NEW_LOAD_ROSTER = """  function applyRosterCampus(campus) {
    staffRows = []; principalRows = [];
    (roster[campus] || []).forEach(p => {
      if (p.need_report === false) return;
      const role = inferRole(p);
      if (role === 'principal') {
        principalRows.push({ campus, name: p.name, target:'', campus_rev:'', campus_refund:'', personal_rev:'', personal_refund:'' });
      } else {
        staffRows.push({ campus, name: p.name, role, level:'', base:'', new_sign:'', renew:'', refund:'', full:'', half:'', consume:'', target:'', zone_consume:'' });
      }
    });
    if (!principalRows.length) {
      principalRows.push({ campus, name: identity?.name || '', target:'', campus_rev:'', campus_refund:'', personal_rev:'', personal_refund:'' });
    }
  }

  async function loadRoster(silent) {
    if (!lockedCampus) {
      if (!silent) alert('请先确认校长身份（从 entry 进入）');
      return false;
    }
    try {
      roster = await (await fetch('/api/roster')).json();
      const campuses = Object.keys(roster).sort();
      $('campusFilter').innerHTML = '<option value="">全部校区</option>' + campuses.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
      if (!document.getElementById('campusList')) {
        const dl = document.createElement('datalist'); dl.id = 'campusList';
        document.body.appendChild(dl);
      }
      document.getElementById('campusList').innerHTML = campuses.map(c => `<option value="${esc(c)}">`).join('');
      applyRosterCampus(lockedCampus);
      render();
      return campusStaffCount(lockedCampus) > 0;
    } catch (e) {
      if (!silent) alert('花名册加载失败');
      return false;
    }
  }

  async function bootstrapCampusData() {
    if (!lockedCampus || !identity) return;
    if (campusStaffCount(lockedCampus) > 0) return;
    const month = monthVal();
    try {
      const q = new URLSearchParams({ month, campus: lockedCampus, name: identity.name });
      const d = await (await fetch('/api/commission-report/mine?' + q)).json();
      if (d.success && d.submitted && d.report) {
        staffRows = Array.isArray(d.report.staff_rows) ? d.report.staff_rows : [];
        principalRows = d.report.principal_row ? [d.report.principal_row] : principalRows;
        if (campusStaffCount(lockedCampus) > 0) {
          render();
          saveLocal();
          return;
        }
      }
    } catch (e) {}
    await loadRoster(true);
  }"""

OLD_INIT = """  (function init() {
    const d = new Date();
    d.setMonth(d.getMonth() - 1);
    $('month').value = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0');
    renderIdentityBar();
    loadLocal();
    if (!staffRows.length && !principalRows.length && lockedCampus) {
      principalRows.push({ campus: lockedCampus, name: identity?.name || '', target:'', campus_rev:'', campus_refund:'', personal_rev:'', personal_refund:'' });
    }
    fetch('/api/roster').then(r => r.json()).then(d => {
      roster = d;
      const campuses = Object.keys(d).sort();
      $('campusFilter').innerHTML = '<option value="">全部校区</option>' + campuses.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
      if (!document.getElementById('campusList')) {
        const dl = document.createElement('datalist'); dl.id = 'campusList';
        dl.innerHTML = campuses.map(c => `<option value="${esc(c)}">`).join('');
        document.body.appendChild(dl);
      }
    }).catch(() => {});
    render();
    refreshSubmitStatus();
    if (typeof JR !== 'undefined' && JR.ensureSession) JR.ensureSession().catch(() => {});
  })();"""

NEW_INIT = """  (async function init() {
    const d = new Date();
    d.setMonth(d.getMonth() - 1);
    $('month').value = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0');
    renderIdentityBar();
    loadLocal();
    if (!principalRows.some(r => r.campus === lockedCampus) && lockedCampus) {
      principalRows = principalRows.filter(r => r.campus !== lockedCampus);
      principalRows.push({ campus: lockedCampus, name: identity?.name || '', target:'', campus_rev:'', campus_refund:'', personal_rev:'', personal_refund:'' });
    }
    try {
      roster = await (await fetch('/api/roster')).json();
      const campuses = Object.keys(roster).sort();
      $('campusFilter').innerHTML = '<option value="">全部校区</option>' + campuses.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
      if (!document.getElementById('campusList')) {
        const dl = document.createElement('datalist'); dl.id = 'campusList';
        dl.innerHTML = campuses.map(c => `<option value="${esc(c)}">`).join('');
        document.body.appendChild(dl);
      }
    } catch (e) {}
    await bootstrapCampusData();
    render();
    refreshSubmitStatus();
    if (typeof JR !== 'undefined' && JR.ensureSession) JR.ensureSession().catch(() => {});
  })();"""

for old, new, label in [
    (OLD_SAVE_LOAD, NEW_SAVE_LOAD, "save/load"),
    (OLD_LOAD_ROSTER, NEW_LOAD_ROSTER, "loadRoster"),
    (OLD_INIT, NEW_INIT, "init"),
]:
    if old not in t:
        if label == "save/load" and "localStoreKey" in t:
            print(f"{label}: already patched")
            continue
        raise SystemExit(f"{label}: anchor missing")
    t = t.replace(old, new, 1)

P.write_text(t, encoding="utf-8")
print("patched ok")

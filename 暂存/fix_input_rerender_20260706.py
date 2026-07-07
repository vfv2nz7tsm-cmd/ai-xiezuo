#!/usr/bin/env python3
"""Fix one-character input bug: stop full innerHTML re-render on every keystroke."""
from pathlib import Path

COMMISSION = Path("/opt/jingrui-daily-v2/html/commission_report.html")
ADMIN = Path("/opt/jingrui-daily-v2/html/admin_config_content.html")

CALC_HELPERS = r"""
  function refreshStaffRowCalcs(tr) {
    const idx = +tr.dataset.idx;
    const r = readStaff(tr);
    if (!Number.isNaN(idx)) staffRows[idx] = r;
    const c = calcStaff(r);
    const vals = [money(c.netNew), money(c.newC), money(c.renewC), c.sess ? money(c.sess) : '—', c.zoneC ? money(c.zoneC) : '—', money(c.commTotal), money(c.payable)];
    tr.querySelectorAll('td.calc').forEach((td, i) => { if (vals[i] !== undefined) td.textContent = vals[i]; });
  }

  function refreshPrincipalRowCalcs(tr) {
    const idx = +tr.dataset.idx;
    const r = readPrincipal(tr);
    if (!Number.isNaN(idx)) principalRows[idx] = r;
    const c = calcPrincipal(r);
    const calcTds = [...tr.querySelectorAll('td')].filter(td => !td.querySelector('input,select'));
    const vals = [
      targetOk(r.target) ? pct(c.campusRate) : '—',
      targetOk(r.target) ? money(c.minTask) : '—',
      c.minTask > 0 ? pct(c.personalRate) : '—',
      money(c.baseL),
      '4%',
      money(c.teamComm),
      c.gateNote,
    ];
    calcTds.forEach((td, i) => {
      if (vals[i] === undefined) return;
      if (i === 5) td.className = 'num ' + (c.gatesOk ? 'calc' : 'calc-zero');
      else if (i === 6) td.className = c.gatesOk ? 'calc' : 'calc-warn';
      else if (i < 5) td.className = 'num calc';
      td.textContent = vals[i];
    });
  }

  function refreshSummaries() {
    const filter = lockedCampus || $('campusFilter').value;
    const staffVis = staffRows.map((r,i)=>({r,i})).filter(x => !filter || x.r.campus === filter);
    const prinVis = principalRows.map((r,i)=>({r,i})).filter(x => !filter || x.r.campus === filter);
    const ss = { newC:0, renewC:0, sess:0, zoneC:0, comm:0, pay:0 };
    staffVis.forEach(({r}) => { const c = calcStaff(r); ss.newC+=c.newC; ss.renewC+=c.renewC; ss.sess+=c.sess; ss.zoneC+=c.zoneC; ss.comm+=c.commTotal; ss.pay+=c.payable; });
    $('staffSum').innerHTML = `<td colspan="13">员工合计 ${staffVis.length} 人</td>
      <td class="num">${money(ss.newC)}</td><td class="num">${money(ss.renewC)}</td><td class="num">${money(ss.sess)}</td>
      <td class="num">${money(ss.zoneC)}</td><td class="num">${money(ss.comm)}</td><td class="num">${money(ss.pay)}</td><td></td>`;
    let teamSum = 0;
    prinVis.forEach(({r}) => { teamSum += calcPrincipal(r).teamComm; });
    $('principalSum').innerHTML = `<td colspan="12">校长合计 ${prinVis.length} 人</td>
      <td class="num">${money(teamSum)}</td><td></td><td></td>`;
    saveLocal();
  }

  function onStaffFieldEdit(el) {
    const tr = el.closest('tr');
    if (!tr) return;
    refreshStaffRowCalcs(tr);
    refreshSummaries();
  }

  function onPrincipalFieldEdit(el) {
    const tr = el.closest('tr');
    if (!tr) return;
    refreshPrincipalRowCalcs(tr);
    refreshSummaries();
  }
"""

OLD_BIND = """  function bindEvents() {
    document.querySelectorAll('#staffBody input, #staffBody select').forEach(el => {
      el.oninput = el.onchange = () => { syncFromDom(); render(); };
    });
    document.querySelectorAll('#principalBody input').forEach(el => {
      el.oninput = el.onchange = () => { syncFromDom(); render(); };
    });"""

NEW_BIND = """  function bindEvents() {
    document.querySelectorAll('#staffBody input, #staffBody select').forEach(el => {
      el.oninput = () => onStaffFieldEdit(el);
      el.onchange = () => onStaffFieldEdit(el);
    });
    document.querySelectorAll('#principalBody input').forEach(el => {
      el.oninput = () => onPrincipalFieldEdit(el);
      el.onchange = () => onPrincipalFieldEdit(el);
    });"""


def patch_commission():
    t = COMMISSION.read_text(encoding="utf-8")
    if "function onStaffFieldEdit" not in t:
        anchor = "  function bindEvents() {"
        if anchor not in t:
            raise SystemExit("commission: bindEvents anchor missing")
        t = t.replace(anchor, CALC_HELPERS + "\n" + anchor, 1)
    if OLD_BIND in t:
        t = t.replace(OLD_BIND, NEW_BIND, 1)
    elif "onStaffFieldEdit" in t:
        print("commission: bindEvents already patched")
    else:
        raise SystemExit("commission: bindEvents block not found")
    COMMISSION.write_text(t, encoding="utf-8")
    print("commission_report.html patched")


def patch_admin():
    t = ADMIN.read_text(encoding="utf-8")
    t = t.replace(
        'oninput="window.jingruiAdmin.updatePersonalTarget',
        'onchange="window.jingruiAdmin.updatePersonalTarget',
    )
    old = """    } else {
      target[k] = Number(v || 0);
    }
    renderPersonalTargets();
    summarize();
  };"""
    new = """    } else {
      target[k] = Number(v || 0);
    }
    if (k === 'name' || k === 'role') renderPersonalTargets();
    summarize();
  };"""
    if old in t:
        t = t.replace(old, new, 1)
    elif "if (k === 'name' || k === 'role') renderPersonalTargets()" in t:
        print("admin: updatePersonalTarget already patched")
    else:
        raise SystemExit("admin: updatePersonalTarget block not found")
    ADMIN.write_text(t, encoding="utf-8")
    print("admin_config_content.html patched")


if __name__ == "__main__":
    patch_commission()
    patch_admin()

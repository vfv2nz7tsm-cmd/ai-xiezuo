#!/usr/bin/env python3
"""修复1A/1B + 修复2：localStorage compat + 公开 roster GET + submitData 事件化"""
import re
import shutil
from datetime import datetime
from pathlib import Path

BASE = Path("/opt/jingrui-daily-v2")
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

ROSTER_BLOCK = """
        if path == "/api/roster":
            roster = self.store.get_roster_config()
            if roster:
                self.send_json(roster)
            else:
                roster_file = self.cfg.get("roster_file", "")
                if roster_file and os.path.exists(roster_file):
                    with open(roster_file, "r", encoding="utf-8") as f:
                        self.send_json(json.load(f))
                else:
                    self.send_json({"campuses": self.cfg.get("campuses", [])})
            return
"""

COMMON_JS = Path(__file__).parent.parent / "脚本" / "_common_js_localStorage.tmp"
# inline common.js patch via replace


def backup(p: Path):
    if p.exists():
        shutil.copy2(p, p.with_suffix(p.suffix + f".bak.fix401_{STAMP}"))


def patch_common_js():
    for rel in ("html/static/common.js", "html/common.js"):
        p = BASE / rel
        if not p.exists():
            continue
        backup(p)
        t = p.read_text(encoding="utf-8")
        t = t.replace("sessionStorage.setItem('jr_compat_token'", "localStorage.setItem('jr_compat_token'")
        t = t.replace("sessionStorage.getItem('jr_compat_token'", "localStorage.getItem('jr_compat_token'")
        t = t.replace("sessionStorage.removeItem('jr_compat_token'", "localStorage.removeItem('jr_compat_token'")
        # remove compat token on probe success
        t = re.sub(
            r"\s*try \{ sessionStorage\.removeItem\('jr_compat_token'\); \} catch \(e\) \{\}\n",
            "\n        # compat: keep jr_compat_token in localStorage during transition\n",
            t,
        )
        t = t.replace(
            "try { sessionStorage.removeItem('jr_compat_token'); } catch (e) {}",
            "# keep jr_compat_token in localStorage as cookie fallback",
        )
        if "# compat:" in t or "# keep jr_compat_token" in t:
            t = t.replace("# compat: keep jr_compat_token in localStorage during transition\n", "")
            t = t.replace("# keep jr_compat_token in localStorage as cookie fallback\n", "")
        # manual fix for probe block
        old_probe = """      if (probe.ok) {
        try { localStorage.removeItem('jr_compat_token'); } catch (e) {}
        params.delete('token');"""
        new_probe = """      if (probe.ok) {
        params.delete('token');"""
        if old_probe not in t:
            old_probe2 = """      if (probe.ok) {
        try { sessionStorage.removeItem('jr_compat_token'); } catch (e) {}
        params.delete('token');"""
            t = t.replace(old_probe2, new_probe)
        else:
            t = t.replace(old_probe, new_probe)
        p.write_text(t, encoding="utf-8")
        print("patched", p)


def patch_app_roster_public():
    p = BASE / "app.py"
    backup(p)
    t = p.read_text(encoding="utf-8")
    marker = "        if path == \"/api/check-submitted\":"
    if "PUBLIC_READ: /api/roster" in t:
        print("app.py roster public already patched")
        return
    idx = t.find(marker)
    if idx < 0:
        raise RuntimeError("check-submitted block not found")
    # insert after check-submitted block ends (before route = EXTRA_ROUTES)
    insert_at = t.find("        route = EXTRA_ROUTES.get((\"GET\", path))", idx)
    if insert_at < 0:
        raise RuntimeError("EXTRA_ROUTES GET not found")
    roster_early = "        # PUBLIC_READ: /api/roster GET 兼容期免鉴权（花名册只读）\n" + ROSTER_BLOCK.strip() + "\n\n"
    t = t[:insert_at] + roster_early + t[insert_at:]
    p.write_text(t, encoding="utf-8")
    print("patched app.py roster public GET")


def patch_consult():
    p = BASE / "html" / "consult.html"
    backup(p)
    t = p.read_text(encoding="utf-8")
    if "jr:submitSuccess" not in t.split("submitData")[1][:200]:
        t = t.replace(
            "if(!d.success)throw new Error(d.error||d.message||'提交失败');return d;}",
            "if(!d.success)throw new Error(d.error||d.message||'提交失败');document.dispatchEvent(new CustomEvent('jr:submitSuccess',{detail:{payload,result:d}}));return d;}",
            1,
        )
    old_wrap = (
        "const oldSubmitData=submitData;submitData=async function(payload){const result=await oldSubmitData(payload);"
        "localStorage.removeItem(draftKey);try{localStorage.setItem(`consult_last_${payload.campus}_${payload.name}`,JSON.stringify(payload));}"
        "catch(e){JR.reportError('saveConsultLast',e);}$('successLayer').classList.add('show');"
        "setTimeout(()=>$('successLayer').classList.remove('show'),1500);updateEarnings();return result;};"
    )
    new_wrap = (
        "document.addEventListener('jr:submitSuccess',function(e){const payload=e.detail.payload;"
        "localStorage.removeItem(draftKey);try{localStorage.setItem(`consult_last_${payload.campus}_${payload.name}`,JSON.stringify(payload));}"
        "catch(err){JR.reportError('saveConsultLast',err);}$('successLayer').classList.add('show');"
        "setTimeout(()=>$('successLayer').classList.remove('show'),1500);updateEarnings();});"
    )
    if old_wrap in t:
        t = t.replace(old_wrap, new_wrap)
    else:
        raise RuntimeError("consult oldSubmitData pattern not found")
    p.write_text(t, encoding="utf-8")
    print("patched consult.html")


def patch_coach():
    p = BASE / "html" / "coach.html"
    backup(p)
    t = p.read_text(encoding="utf-8")

    old_submit = """async function submitData(payload) {
    const resp = await fetchWithTimeout(`${API_SERVER}/api/submit`, {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify(payload)
    });
    const data = await resp.json();
    if (data.already_submitted && confirm(`${data.message}\\n是否覆盖更新？`)) {
        return submitData({...payload, force: true});
    }
    if (!data.success) throw new Error(data.error || data.message || '提交失败');
    return data;
}"""
    new_submit = """async function submitData(payload) {
    const resp = await fetchWithTimeout(apiUrlWithCompat(`${API_SERVER}/api/submit`), {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify(payload),
        credentials: 'include'
    });
    const data = await resp.json();
    if (data.already_submitted && confirm(`${data.message}\\n是否覆盖更新？`)) {
        return submitData({...payload, force: true});
    }
    if (!data.success) throw new Error(data.error || data.message || '提交失败');
    document.dispatchEvent(new CustomEvent('jr:submitSuccess', { detail: { payload, result: data } }));
    return data;
}"""
    if "jr:submitSuccess" not in t.split("async function submitData")[1][:400]:
        if old_submit in t:
            t = t.replace(old_submit, new_submit)
        else:
            raise RuntimeError("coach submitData block not found")

    old_enhance = """    const oldSubmitData = submitData;
    submitData = async function(payload) {
        const result = await oldSubmitData(payload);
        localStorage.removeItem(draftKey);
        try{localStorage.setItem(`coach_last_${payload.campus}_${payload.name}`,JSON.stringify(payload));}catch(e){}
        $('successLayer').classList.add('show');
        setTimeout(() => $('successLayer').classList.remove('show'), 1500);
        updateEarnings();
        return result;
    };"""
    new_enhance = """    document.addEventListener('jr:submitSuccess', function(e) {
        const payload = e.detail.payload;
        localStorage.removeItem(draftKey);
        try{localStorage.setItem(`coach_last_${payload.campus}_${payload.name}`,JSON.stringify(payload));}catch(err){}
        $('successLayer').classList.add('show');
        setTimeout(() => $('successLayer').classList.remove('show'), 1500);
        updateEarnings();
    });"""
    if old_enhance in t:
        t = t.replace(old_enhance, new_enhance)

    old_fs = """    const oldSubmitFS=submitData;
    submitData=async function(payload){
        const r=await oldSubmitFS(payload);
        try{localStorage.removeItem(draftKey);}catch(e){}
        list.innerHTML='';
        return r;
    };"""
    new_fs = """    document.addEventListener('jr:submitSuccess', function() {
        try{localStorage.removeItem(draftKey);}catch(e){}
        list.innerHTML='';
    });"""
    if old_fs in t:
        t = t.replace(old_fs, new_fs)

    old_ls = """    const oldSubmitLS=submitData;
    submitData=async function(payload){
        const r=await oldSubmitLS(payload);
        try{localStorage.removeItem(draftKey);}catch(e){}
        list.innerHTML='';
        syncRows();
        return r;
    };"""
    new_ls = """    document.addEventListener('jr:submitSuccess', function() {
        try{localStorage.removeItem(draftKey);}catch(e){}
        list.innerHTML='';
        syncRows();
    });"""
    if old_ls in t:
        t = t.replace(old_ls, new_ls)

    old_cl = """  const oldSubmitCL=submitData;
  submitData=async function(payload){
    const r=await oldSubmitCL(payload);
    try{localStorage.removeItem(draftKey);}catch(e){}
    list.innerHTML='';
    add({});
    return r;
  };"""
    new_cl = """  document.addEventListener('jr:submitSuccess', function() {
    try{localStorage.removeItem(draftKey);}catch(e){}
    list.innerHTML='';
    add({});
  });"""
    if old_cl in t:
        t = t.replace(old_cl, new_cl)

    if "oldSubmit" in t:
        raise RuntimeError("coach still has oldSubmit wrappers: " + str([m.start() for m in re.finditer("oldSubmit", t)]))

    p.write_text(t, encoding="utf-8")
    print("patched coach.html")


def main():
    patch_common_js()
    patch_app_roster_public()
    patch_consult()
    patch_coach()
    print("OK fix401", STAMP)


if __name__ == "__main__":
    main()

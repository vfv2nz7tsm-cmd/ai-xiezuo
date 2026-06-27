#!/usr/bin/env python3
"""Patch coach/consult/principal feishu validation — 2026-06-04."""
from __future__ import annotations

import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path("/opt/jingrui-daily-v2/html")

VALIDATE_FIELD_OLD_PATTERNS = [
    re.compile(
        r"function validateField\(el\)\{ const box=el\.closest\('\.field'\); if\(!box\) return true; box\.classList\.remove\('invalid'\); const old=box\.querySelector\('\.field-error'\); if\(old\) old\.remove\(\); let msg=''; if\(el\.closest\('\.field'\)\?\.textContent\.includes\('\*'\) && !el\.value\) msg='这是必填项'; if\(el\.type==='number' && Number\(el\.value\)<0\) msg='不能为负数'; if\(msg\)\{ box\.classList\.add\('invalid'\); box\.insertAdjacentHTML\('beforeend',`<div class=\"field-error\">\$\{msg\}</div>`\); return false; \} return true; \}"
    ),
    re.compile(
        r"function validateField\(el\)\{const box=el\.closest\('\.field'\);if\(!box\)return true;box\.classList\.remove\('invalid'\);const old=box\.querySelector\('\.field-error'\);if\(old\)old\.remove\(\);let msg='';if\(box\.textContent\.includes\('\*'\)&&!el\.value\)msg='这是必填项';if\(el\.type==='number'&&Number\(el\.value\)<0\)msg='不能为负数';if\(msg\)\{box\.classList\.add\('invalid'\);box\.insertAdjacentHTML\('beforeend',`<div class=\"field-error\">\$\{msg\}</div>`\);return false\}return true\}"
    ),
]

VALIDATE_FIELD_NEW = """function validateField(el) {
    const box = el.closest('.field');
    if (!box) return true;
    box.classList.remove('invalid');
    const old = box.querySelector('.field-error');
    if (old) old.remove();
    let msg = '';
    if (el.dataset.required === 'true' && !String(el.value || '').trim()) msg = '这是必填项';
    if (el.type === 'number' && el.value !== '' && Number(el.value) < 0) msg = '不能为负数';
    if (msg) {
        box.classList.add('invalid');
        box.insertAdjacentHTML('beforeend', `<div class="field-error">${msg}</div>`);
        return false;
    }
    return true;
}"""

VALIDATE_FIELD_NEW_MIN = (
    "function validateField(el){const box=el.closest('.field');if(!box)return true;"
    "box.classList.remove('invalid');const old=box.querySelector('.field-error');if(old)old.remove();"
    "let msg='';if(el.dataset.required==='true'&&!String(el.value||'').trim())msg='这是必填项';"
    "if(el.type==='number'&&el.value!==''&&Number(el.value)<0)msg='不能为负数';"
    "if(msg){box.classList.add('invalid');box.insertAdjacentHTML('beforeend',"
    "`<div class=\"field-error\">${msg}</div>`);return false}return true}"
)

RUN_VALIDATION_HELPER = """
function runFieldValidation() {
    let ok = true;
    const seen = new Set();
    function check(el) {
        if (!el || seen.has(el)) return;
        if (el.id === 'remark' || el.id === 'leave' || el.id === 'absent') return;
        seen.add(el);
        if (!validateField(el)) ok = false;
    }
    fields.forEach(check);
    document.querySelectorAll('[data-required=\"true\"]').forEach(check);
    return ok;
}
""".strip()

RUN_VALIDATION_HELPER_MIN = (
    "function runFieldValidation(){let ok=true;const seen=new Set();"
    "function check(el){if(!el||seen.has(el))return;"
    "if(el.id===\"remark\"||el.id===\"leave\"||el.id===\"absent\")return;"
    "seen.add(el);if(!validateField(el))ok=false;}"
    "fields.forEach(check);document.querySelectorAll('[data-required=\"true\"]').forEach(check);return ok;}"
)


def backup(path: Path) -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(path, path.with_name(path.name + f".bak.validate_{ts}"))


def replace_validate_field(text: str, minified: bool = False) -> str:
    new = VALIDATE_FIELD_NEW_MIN if minified else VALIDATE_FIELD_NEW
    for pat in VALIDATE_FIELD_OLD_PATTERNS:
        if pat.search(text):
            return pat.sub(new, text, count=1)
    raise SystemExit("validateField pattern not found")


def inject_run_validation(text: str, after: str, minified: bool) -> str:
    helper = RUN_VALIDATION_HELPER_MIN if minified else RUN_VALIDATION_HELPER
    if "function runFieldValidation" in text:
        return text
    idx = text.find(after)
    if idx < 0:
        raise SystemExit(f"anchor not found: {after[:40]}")
    return text[:idx] + helper + "\n" + text[idx:]


def patch_coach(text: str) -> str:
    text = replace_validate_field(text, minified=False)
    text = re.sub(
        r"function validate\(payload\) \{\s*if \(!payload\.campus\) return '请选择校区';\s*if \(!payload\.name\) return '请填写姓名';\s*if \(payload\.lessons < 0 \|\| payload\.consume_amt < 0 \|\| payload\.consume_num < 0\) return '数字不能为负数';\s*return '';\s*\}",
        "function validate(payload) {\n    if (!payload.campus) return '请选择校区';\n    if (!payload.name) return '请填写姓名';\n    return '';\n}",
        text,
        count=1,
    )
    text = text.replace(
        '<textarea id="trainingQuality" placeholder',
        '<textarea id="trainingQuality" data-required="true" placeholder',
        1,
    )
    for aid in ("tomorrowAction1", "tomorrowAction2", "tomorrowAction3"):
        text = text.replace(
            f'<input id="{aid}" placeholder',
            f'<input id="{aid}" data-required="true" placeholder',
            1,
        )
    text = inject_run_validation(text, "function softCheck(p)", minified=False)
    text = text.replace(
        "        fields.forEach(validateField);\n        if(err){ toast('errorToast', err); return; }",
        "        if (err || !runFieldValidation()) { if (err) toast('errorToast', err); return; }",
        1,
    )
    return text


def patch_consult(text: str) -> str:
    text = replace_validate_field(text, minified=True)
    text = re.sub(
        r"function validate\(p\)\{if\(!p\.campus\)return'请选择校区';if\(!p\.name\)return'请填写姓名';if\(\[[^\]]+\]\.some\(n=>n<0\)\)return'数字不能为负数';return'';\}",
        "function validate(p){if(!p.campus)return'请选择校区';if(!p.name)return'请填写姓名';return'';}",
        text,
        count=1,
    )
    if "id=\"tomorrowAction1\"" not in text:
        insert = (
            '            <div class="field"><label>明日 3 件必做动作</label>'
            '<input id="tomorrowAction1" data-required="true" placeholder="动作 1" style="margin-bottom:8px;">'
            '<input id="tomorrowAction2" data-required="true" placeholder="动作 2" style="margin-bottom:8px;">'
            '<input id="tomorrowAction3" data-required="true" placeholder="动作 3"></div>\n'
        )
        text = text.replace(
            '            <div class="field"><label>备注</label><input id="remark"',
            insert + '            <div class="field"><label>备注</label><input id="remark"',
            1,
        )
    if "tomorrow_actions" not in text.split("function buildPayload")[1][:800]:
        text = text.replace(
            "parent_feedback:val('parentFeedback'),tomorrow_plan:val('tomorrowPlan'),",
            "parent_feedback:val('parentFeedback'),tomorrow_actions:[val('tomorrowAction1'),val('tomorrowAction2'),val('tomorrowAction3')].map(s=>s.trim()).filter(Boolean),tomorrow_plan:val('tomorrowPlan'),",
            1,
        )
        text = text.replace(
            "明日动作：${p.tomorrow_plan||'无'}",
            "明日动作：${(p.tomorrow_actions&&p.tomorrow_actions.length)?p.tomorrow_actions.map((a,i)=>`${i+1}. ${a}`).join('\\n'):(p.tomorrow_plan||'无')}",
            1,
        )
    text = inject_run_validation(
        text,
        "function updateHero(){const n=val('name')",
        minified=True,
    )
    text = text.replace(
        "fields.forEach(validateField);if(err)return;",
        "if(err||!runFieldValidation())return;",
        1,
    )
    return text


def patch_principal(text: str) -> str:
    text = replace_validate_field(text, minified=True)
    text = re.sub(
        r"function validate\(p\)\{if\(!p\.campus\)return'请选择校区';if\(!p\.name\)return'请填写姓名';if\(\[[^\]]+\]\.some\(n=>n<0\)\)return'数字不能为负数';return'';\}",
        "function validate(p){if(!p.campus)return'请选择校区';if(!p.name)return'请填写姓名';return'';}",
        text,
        count=1,
    )
    text = text.replace(
        '<input type="number" id="present" value="0"',
        '<input type="number" id="present" data-required="true" value="0"',
        1,
    )
    text = text.replace(
        "function template(data){\n    data=data||{};",
        "function template(data,reqTitle){\n    data=data||{};\n    const reqAttr=reqTitle?' data-required=\"true\"':'';",
        1,
    )
    text = text.replace(
        '<input type="text" data-k="title" placeholder="事项（例：盯顾问续费池跟进）" value="${escAttr(data.title)}"',
        '<input type="text" data-k="title"${reqAttr} placeholder="事项（例：盯顾问续费池跟进）" value="${escAttr(data.title)}"',
        1,
    )
    text = text.replace(
        "for(let i=0;i<3;i++) list.appendChild(template({}));",
        "for(let i=0;i<3;i++) list.appendChild(template({},true));",
        2,
    )
    text = inject_run_validation(
        text,
        "function updateHero(){const n=val('name'),c=val('campus')",
        minified=True,
    )
    text = text.replace(
        "fields.forEach(validateField);if(err)return;",
        "if(err||!runFieldValidation())return;",
        1,
    )
    return text


def main() -> None:
    patches = {
        "coach_feishu.html": patch_coach,
        "consult_feishu.html": patch_consult,
        "principal_feishu.html": patch_principal,
    }
    for name, fn in patches.items():
        path = ROOT / name
        if not path.exists():
            print("MISSING", path, file=sys.stderr)
            sys.exit(1)
        backup(path)
        raw = path.read_text(encoding="utf-8")
        out = fn(raw)
        path.write_text(out, encoding="utf-8")
        print("OK", name)
    print("done")


if __name__ == "__main__":
    main()

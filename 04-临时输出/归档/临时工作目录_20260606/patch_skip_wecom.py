#!/usr/bin/env python3
"""Patch feishu HTML pages: skip_wecom_push URL param + unified wecom after submit."""
from pathlib import Path

HTML_DIR = Path("/opt/jingrui-daily-v2/html")

SKIP_FN = (
    'function skipWecomPushFromUrl(){'
    'const v=new URLSearchParams(location.search).get("skip_wecom_push");'
    'return v==="1"||v==="true"||v==="yes";}\n'
)

PERFORM_SUBMIT = """async function performSubmit() {
    const btn = $('submitBtn');
    const p = buildPayload();
    const err = validate(p);
    if (err) { toast('errorToast', err); return; }
    btn.disabled = true;
    btn.textContent = '提交中...';
    try {
        log('提交日报数据...');
        const result = await submitData(p);
        if (p.skip_wecom_push) {
            toast('successToast', '已提交（测试模式，未推送企微）');
            log('完成：已入库（skip_wecom_push）');
        } else if (result.wecom_pushed) {
            toast('successToast', '已提交并推送企业微信');
            log('完成：已入库并推送企微');
        } else {
            log('推送企业微信...');
            await sendWecom(buildText(p));
            toast('successToast', '已提交并推送企业微信');
            log('完成');
        }
    } catch (e) {
        toast('errorToast', e.message || '提交失败');
        log('失败：' + (e.message || ''));
        const text = buildText(p);
        if (navigator.clipboard) await navigator.clipboard.writeText(text);
    } finally {
        btn.disabled = false;
        btn.textContent = '提交日报到企业微信';
    }
}
"""


def patch_coach(text: str) -> str:
    if "function skipWecomPushFromUrl" not in text:
        text = text.replace(
            "const ENTRY_IDENTITY_KEY = 'jingrui_entry_identity_v1';\nfunction readEntryIdentity() {",
            "const ENTRY_IDENTITY_KEY = 'jingrui_entry_identity_v1';\n" + SKIP_FN + "function readEntryIdentity() {",
            1,
        )
    text = text.replace(
        "        remark: val('remark'),\n        force\n    };",
        "        remark: val('remark'),\n        force,\n        ...(skipWecomPushFromUrl() ? { skip_wecom_push: true } : {})\n    };",
        1,
    )
    start = text.find("async function performSubmit()")
    end = text.find("/* V3 草稿、", start)
    if start < 0 or end < 0:
        raise ValueError("coach performSubmit markers not found")
    return text[:start] + PERFORM_SUBMIT + "\n\n" + text[end:]


def patch_consult(text: str) -> str:
    if "function skipWecomPushFromUrl" not in text:
        text = text.replace(
            "function readEntryIdentity(){const p=new URLSearchParams(location.search);",
            SKIP_FN + "function readEntryIdentity(){const p=new URLSearchParams(location.search);",
            1,
        )
    old_handler = (
        "$('submitBtn').addEventListener('click',async()=>{const btn=$('submitBtn');const p=buildPayload();"
        "const err=validate(p);if(err)return toast('errorToast',err);btn.disabled=true;btn.textContent='提交中...';"
        "try{log('提交日报数据...');await submitData(p);log('推送企业微信...');await sendWecom(buildText(p));"
        "toast('successToast','已提交并推送企业微信');log('完成');}catch(e){toast('errorToast',e.message||'提交失败');"
        "log(`失败：${e.message}`);const text=buildText(p);if(navigator.clipboard)await navigator.clipboard.writeText(text);"
        "}finally{btn.disabled=false;btn.textContent='提交日报到企业微信';}});"
    )
    if old_handler not in text:
        raise ValueError("consult old submit handler not found")
    text = text.replace(old_handler, PERFORM_SUBMIT.rstrip(), 1)
    text = text.replace(
        "function buildPayload(force=false){return{type:'consult',",
        "function buildPayload(force=false){const _base={type:'consult',",
        1,
    )
    text = text.replace(
        ",remark:val('remark'),force};}",
        ",remark:val('remark'),force};if(skipWecomPushFromUrl())_base.skip_wecom_push=true;return _base;}",
        1,
    )
    text = text.replace(
        "$('confirmSubmit').addEventListener('click',()=>{confirmedSubmit=true;$('confirmModal').classList.remove('show');$('submitBtn').click();setTimeout(()=>confirmedSubmit=false,0)});",
        "$('confirmSubmit').addEventListener('click',()=>{$('confirmModal').classList.remove('show');performSubmit();});",
        1,
    )
    text = text.replace(
        "$('submitBtn').addEventListener('click',e=>{if(confirmedSubmit)return;const p=buildPayload(),err=validate(p);",
        "$('submitBtn').addEventListener('click',e=>{const p=buildPayload(),err=validate(p);",
        1,
    )
    return text


def patch_principal(text: str) -> str:
    if "function skipWecomPushFromUrl" not in text:
        text = text.replace(
            "function readEntryIdentity(){const p=new URLSearchParams(location.search);",
            SKIP_FN + "function readEntryIdentity(){const p=new URLSearchParams(location.search);",
            1,
        )
    text = text.replace(
        "function buildPayload(force=false){return{type:'principal',",
        "function buildPayload(force=false){const _base={type:'principal',",
        1,
    )
    text = text.replace(
        ",remark:val('remark'),force};}",
        ",remark:val('remark'),force};if(skipWecomPushFromUrl())_base.skip_wecom_push=true;return _base;}",
        1,
    )
    old = (
        "const result=await submitData(p);if(result.wecom_pushed){log('完成：已入库并推送企微');}"
        "else{log('推送企业微信...');await sendWecom(buildText(p));log('完成');}"
        "toast('successToast','已提交并推送企业微信');"
    )
    new = (
        "const result=await submitData(p);"
        "if(p.skip_wecom_push){log('完成：已入库（skip_wecom_push）');toast('successToast','已提交（测试模式，未推送企微）');}"
        "else if(result.wecom_pushed){log('完成：已入库并推送企微');toast('successToast','已提交并推送企业微信');}"
        "else{log('推送企业微信...');await sendWecom(buildText(p));log('完成');toast('successToast','已提交并推送企业微信');}"
    )
    if old not in text:
        raise ValueError("principal submit handler not found")
    return text.replace(old, new, 1)


def main():
    patches = {
        "coach_feishu.html": patch_coach,
        "consult_feishu.html": patch_consult,
        "principal_feishu.html": patch_principal,
    }
    for name, fn in patches.items():
        path = HTML_DIR / name
        original = path.read_text(encoding="utf-8")
        updated = fn(original)
        path.write_text(updated, encoding="utf-8")
        print(f"{name}: OK")


if __name__ == "__main__":
    main()

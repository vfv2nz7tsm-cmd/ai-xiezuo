#!/usr/bin/env python3
"""只读真源门禁：检测双真源回归、权限扩大、凭证与 bootstrap fallback。"""
from __future__ import annotations

import ast
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

BASE = Path(os.environ.get("JINGRUI_BASE_DIR", "/opt/jingrui-daily-v2"))
REPORTS_DB = BASE / "data" / "reports.sqlite3"
JINGRUI_DB = BASE / "jingrui.db"
BACKUP_LINK = BASE / "system_backups" / "latest"

INVENTORY_HANDLER_GUARDS: dict[str, str] = {
    "save_item": "_assert_platform_or_hr",
    "delete_item": "_assert_platform_or_hr",
    "add_in": "_assert_session_principal",
    "apply_out": "_assert_session_principal",
    "approve_out": "_assert_platform_or_hr_actor",
    "open_period": "_assert_platform_or_hr_actor",
    "close_period": "_assert_platform_or_hr",
    "submit_check": "_assert_session_principal",
}


def _call_func_name(node: ast.AST) -> str | None:
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _handler_call_names(source: str, handler_name: str) -> set[str]:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == handler_name:
            names: set[str] = set()
            for child in ast.walk(node):
                if isinstance(child, ast.Call):
                    name = _call_func_name(child)
                    if name:
                        names.add(name)
            return names
    return set()


def _inventory_guard_failures(source: str) -> list[str]:
    fails: list[str] = []
    try:
        ast.parse(source)
    except SyntaxError as exc:
        return [f"inventory_syntax:{exc}"]

    for fn_name, required in INVENTORY_HANDLER_GUARDS.items():
        calls = _handler_call_names(source, fn_name)
        if not calls and fn_name not in source:
            fails.append(f"inventory_handler_missing:{fn_name}")
            continue
        if required not in calls:
            fails.append(f"inventory_handler_missing_call:{fn_name}:{required}")

    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "_assert_session_principal":
            block = ast.get_source_segment(source, node) or ""
            if "platform_console" in block or 'role_ok("platform_console")' in block:
                fails.append("inventory_principal_platform_bypass")
    return fails


def _apply_mutation(original: str, old: str, new: str, label: str) -> tuple[str, str | None]:
    if old not in original:
        return original, f"regression_mutation_noop:{label}"
    return original.replace(old, new, 1), None


def _regression_self_tests() -> list[str]:
    inv_path = BASE / "routes" / "inventory.py"
    if not inv_path.is_file():
        return ["regression_inventory_missing"]
    original = inv_path.read_text(encoding="utf-8")
    baseline = _inventory_guard_failures(original)
    if baseline:
        return [f"regression_baseline_broken:{baseline}"]

    fails: list[str] = []
    cases = [
        (
            "close_period_comment_guard",
            "def close_period(http, body):\n    if not _assert_platform_or_hr(http):\n        return",
            "def close_period(http, body):\n    # _assert_platform_or_hr(http)\n    pass",
        ),
        (
            "submit_check_comment_guard",
            "    if not _assert_session_principal(http, campus=campus, body_name=checker):\n        return",
            "    # _assert_session_principal(http, campus=campus, body_name=checker)\n    pass",
        ),
        (
            "approve_out_remove_actor",
            "    if not _assert_platform_or_hr_actor(\n        http, approved_by, \"只能以本人身份审批\", \"仅 HR 经理可审批\"\n    ):\n        return",
            "    pass  # approve guard removed",
        ),
        (
            "open_period_remove_actor",
            "    if not _assert_platform_or_hr_actor(\n        http, opened_by, \"只能以本人身份开启盘点周期\", \"仅 HR 经理可开启盘点周期\"\n    ):\n        return",
            "    pass  # open guard removed",
        ),
        (
            "principal_platform_bypass",
            "    if not _person_matches(session_name, bind_campus, principal=True):",
            '    if session.get("platform_console") or http.role_ok("platform_console"):\n        return session\n'
            "    if not _person_matches(session_name, bind_campus, principal=True):",
        ),
    ]
    for label, old, new in cases:
        mutated, noop = _apply_mutation(original, old, new, label)
        if noop:
            fails.append(noop)
            continue
        if not _inventory_guard_failures(mutated):
            fails.append(f"regression_{label}_not_detected")
    return fails


def _audit() -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warnings: list[str] = []
    sys.path.insert(0, str(BASE))

    try:
        from lib.runtime_truth import (
            PLATFORM_CONSOLE_BREAK_GLASS,
            count_stale_wecom_maps,
            is_platform_console_active,
            load_active_staff,
            principal_source_diffs,
            staff_lookup,
        )
        stale = count_stale_wecom_maps()
        if stale > 0:
            warnings.append(f"stale_wecom_map_count={stale}")
        diffs = principal_source_diffs()
        if diffs:
            warnings.append(f"principal_source_diffs={len(diffs)}")
        console_names = sorted({
            p["name"]
            for p in load_active_staff()
            if is_platform_console_active(p["name"], p.get("campus", ""))
        })
        warnings.append(f"platform_console_active_count={len(console_names)}")
        for name in PLATFORM_CONSOLE_BREAK_GLASS:
            if not staff_lookup(name) and is_platform_console_active(name):
                fails.append(f"inactive_break_glass_allowed:{name}")
        for p in load_active_staff():
            name = p["name"]
            if name in PLATFORM_CONSOLE_BREAK_GLASS:
                continue
            campus = (p.get("campus") or "").strip()
            role = (p.get("role") or "").lower()
            if campus != "总部" or role != "ops":
                if is_platform_console_active(name, campus):
                    fails.append(f"non_hq_ops_granted_console:{name}")
    except Exception as exc:
        fails.append(f"runtime_truth_import:{exc}")

    app_py = BASE / "app.py"
    if app_py.is_file():
        text = app_py.read_text(encoding="utf-8", errors="ignore")
        if "import_staff_from_roster()" in text and "bootstrap_config_tables" in text:
            try:
                tree = ast.parse(text)
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef) and node.name == "bootstrap_config_tables":
                        block = ast.get_source_segment(text, node) or ""
                        if "import_staff_from_roster" in block or "import_targets_from_file" in block:
                            fails.append("bootstrap_auto_import_legacy_files")
            except SyntaxError:
                if re.search(r"import_staff_from_roster\(\)", text):
                    fails.append("bootstrap_auto_import_legacy_files")
        if re.search(r'self\.cfg\.get\(["\']wechat_webhook', text):
            fails.append("app_reads_config_webhook")
        if "def load_roster_data" in text:
            seg = text.split("def load_roster_data", 1)[1].split("\n    def ", 1)[0]
            if "json.load" in seg and "roster_file" in seg:
                fails.append("api_roster_json_fallback")

    inv_py = BASE / "routes" / "inventory.py"
    if inv_py.is_file():
        fails.extend(_inventory_guard_failures(inv_py.read_text(encoding="utf-8", errors="ignore")))

    fails.extend(_regression_self_tests())

    for path in (BASE / "routes" / "wecom_auth.py", BASE / "routes" / "inventory.py"):
        if path.is_file() and "ROSTER_JSON" in path.read_text(encoding="utf-8", errors="ignore"):
            fails.append(f"legacy_runtime_ref:{path.relative_to(BASE)}")

    if BACKUP_LINK.exists():
        target = BACKUP_LINK.resolve()
        if not (target / "jingrui.db").is_file():
            fails.append("backup_missing_jingrui_db")
        if not (target / "reports.sqlite3").is_file():
            fails.append("backup_missing_reports_db")
        secure_env = target / "secure" / "push_webhooks.env"
        if not secure_env.is_file():
            fails.append("backup_missing_push_webhooks_env")
    else:
        fails.append("backup_latest_missing")

    cfg_backup = BACKUP_LINK.resolve() / "config.json" if BACKUP_LINK.exists() else None
    if cfg_backup and cfg_backup.is_file():
        cfg = json.loads(cfg_backup.read_text(encoding="utf-8"))
        for k in ("wechat_webhook", "feishu_webhook"):
            if k not in cfg:
                continue
            val = cfg.get(k)
            if val is not None and str(val).strip() and str(val).strip() != "***REDACTED***":
                fails.append(f"backup_config_webhook_not_redacted:{k}")

    if REPORTS_DB.is_file() and JINGRUI_DB.is_file():
        with sqlite3.connect(REPORTS_DB, timeout=10) as conn:
            legacy_campus = conn.execute("SELECT COUNT(*) FROM campus_targets").fetchone()[0]
            legacy_personal = conn.execute("SELECT COUNT(*) FROM personal_targets").fetchone()[0]
        with sqlite3.connect(JINGRUI_DB, timeout=10) as conn:
            canon_campus = conn.execute("SELECT COUNT(*) FROM campus_targets").fetchone()[0]
            canon_personal = conn.execute("SELECT COUNT(*) FROM personal_targets").fetchone()[0]
        if legacy_campus > 0 or legacy_personal > 0:
            warnings.append(
                f"reports_db_legacy_targets_present:campus={legacy_campus},personal={legacy_personal}"
            )
        if canon_campus < 1 or canon_personal < 1:
            fails.append(
                f"jingrui_targets_empty:campus={canon_campus},personal={canon_personal}"
            )
    else:
        fails.append("canonical_db_missing")

    return fails, warnings


def main() -> int:
    fails, warnings = _audit()
    row = {"success": not fails, "failures": fails, "warnings": warnings}
    print(json.dumps(row, ensure_ascii=False))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

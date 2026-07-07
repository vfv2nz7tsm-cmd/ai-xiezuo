#!/usr/bin/env python3
"""生成 Cursor 冲刺最终交付包 manifest.csv（只索引，不复制文件）。"""

from __future__ import annotations

import csv
from pathlib import Path

WORKSPACE = Path("/Users/sardguo/Desktop/AI工作台")
OUT = WORKSPACE / "暂存" / "Cursor冲刺最终交付包_20260701"

# (path, type, purpose, deletable, reusable, sensitive)
ENTRIES: list[tuple[str, str, str, str, str, str]] = [
    # --- 脚本真源 ---
    ("脚本/jingrui_daily/build_missing_lesson_sessions_packet.py", "python", "课节明细催办包生成器", "否", "是", "否"),
    ("脚本/jingrui_daily/README.md", "doc", "工具1说明", "否", "是", "否"),
    ("脚本/audit_ai_workbench_links.py", "python", "AI工作台断链巡检", "否", "是", "否"),
    ("脚本/audit_ai_workbench_links.md", "doc", "工具2说明", "否", "是", "否"),
    ("脚本/audit_obsidian_vault.py", "python", "Obsidian专项巡检", "否", "是", "否"),
    ("脚本/audit_obsidian_vault.md", "doc", "工具5-OB说明", "否", "是", "否"),
    ("脚本/marketing/short_video_weekly_intake.py", "python", "短视频周报录入", "否", "是", "否"),
    ("脚本/marketing/README.md", "doc", "工具3说明", "否", "是", "否"),
    ("脚本/xiaomai_course_package_preflight.py", "python", "小麦课包导入前预检", "否", "是", "否"),
    ("脚本/xiaomai_course_package_preflight.md", "doc", "工具4说明", "否", "是", "否"),
    ("脚本/merge_short_video_weekly_20260628.py", "python", "短视频周报历史合并", "否", "是", "否"),
    ("脚本/README.md", "doc", "脚本总索引", "否", "是", "否"),
    # --- fixtures ---
    ("脚本/fixtures/README.md", "fixture", "回归夹具总说明", "否", "是", "否"),
    ("脚本/fixtures/lesson_sessions/missing_lesson_sessions_input.csv", "fixture", "工具1 smoke 输入", "否", "是", "否"),
    ("脚本/fixtures/short_video/input_accounts.csv", "fixture", "工具3 smoke 输入", "否", "是", "否"),
    ("脚本/fixtures/xiaomai_course_package/sample_course_packages.csv", "fixture", "工具4 smoke 输入（已脱敏）", "否", "是", "否"),
    ("脚本/fixtures/workbench_audit/smoke_expectations.json", "fixture", "工具2 smoke 期望", "否", "是", "否"),
    ("脚本/fixtures/salary_ui/salary_lesson_detail_mock.html", "fixture", "工具5 UI mock 真源", "否", "是", "否"),
    # --- quality gates ---
    ("脚本/quality_gates/run_all_local_checks.sh", "shell", "质量门禁一键执行", "否", "是", "否"),
    ("脚本/quality_gates/scan_sensitive_outputs.py", "python", "隐私/密钥扫描", "否", "是", "否"),
    ("脚本/quality_gates/check_html_deliverables.py", "python", "HTML交付物检查", "否", "是", "否"),
    ("脚本/quality_gates/README.md", "doc", "质量门禁说明", "否", "是", "否"),
    # --- smoke ---
    ("暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh", "shell", "五工具 smoke v2 一键脚本", "否", "是", "否"),
    ("暂存/Cursor冲刺成果验收_20260701/smoke_results_v2.md", "doc", "smoke v2 结果摘要", "可", "是", "否"),
    ("暂存/Cursor冲刺成果验收_20260701/smoke_runs_v2/", "smoke_dir", "smoke v2 产出（可重跑生成）", "可", "否", "否"),
    ("暂存/Cursor冲刺成果验收_20260701/smoke_runs/", "smoke_dir", "smoke v1 历史产出", "可", "否", "低"),
    # --- 第一波工具产出 ---
    ("暂存/日报课节明细催办包_20260701/report.html", "report", "工具1 首轮报告", "可", "是", "否"),
    ("暂存/AI工作台巡检_20260701/report.html", "report", "工具2 首轮报告", "可", "是", "否"),
    ("暂存/短视频周报录入/output_20260701/report.html", "report", "工具3 首轮报告", "可", "是", "否"),
    ("暂存/小麦课包预检_20260701/preflight_report.html", "report", "工具4 首轮报告", "可", "是", "低"),
    ("暂存/小麦课包预检_20260701/sample_course_packages.csv", "csv", "工具4 旧 sample（含完整手机号）", "可", "否", "是"),
    ("暂存/salary_lesson_detail_ui_patch_20260701/salary_lesson_detail_mock.html", "report", "工具5 UI mock 展示页", "可", "是", "低"),
    # --- 各波次交付 ---
    ("暂存/Cursor冲刺成果验收_20260701/report.html", "report", "第二波验收总控台", "否", "是", "否"),
    ("暂存/Cursor冲刺成果验收_20260701/cursor_tools_index.md", "doc", "老板简版工具索引", "否", "是", "否"),
    ("暂存/Cursor冲刺成果验收_20260701/handoff_to_codex.md", "doc", "Codex复核交接", "否", "是", "否"),
    ("暂存/Cursor冲刺成果验收_20260701/issues_to_fix.csv", "csv", "待修复问题清单", "可", "是", "否"),
    ("暂存/Cursor冲刺低风险修复_20260701/report.html", "report", "第三波低风险修复报告", "可", "是", "否"),
    ("暂存/Cursor冲刺fixtures整理_20260701/report.html", "report", "第四波A fixtures整理", "可", "是", "否"),
    ("暂存/HTML成品人工验收清单_20260701/checklist.html", "report", "第四波B HTML人工验收", "否", "是", "否"),
    ("暂存/Cursor质量门禁_20260701/report.html", "report", "第四波C 质量门禁总报告", "可", "是", "否"),
    ("暂存/Cursor质量门禁_20260701/issues.csv", "csv", "质量门禁问题合并", "可", "是", "否"),
    ("暂存/AI工作台本地工具入口_20260701.html", "report", "本地工具导航入口", "否", "是", "否"),
    # --- 本包 ---
    ("暂存/Cursor冲刺最终交付包_20260701/index.html", "report", "第五波最终老板入口", "否", "是", "否"),
    ("暂存/Cursor冲刺最终交付包_20260701/manifest.csv", "csv", "全量文件索引清单", "否", "是", "否"),
    ("暂存/Cursor冲刺最终交付包_20260701/next_actions.md", "doc", "P0/P1/P2后续动作", "否", "是", "否"),
    ("暂存/Cursor冲刺最终交付包_20260701/archive_readme.md", "doc", "归档与清理说明", "否", "是", "否"),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "manifest.csv"
    rows = []
    for rel, typ, purpose, deletable, reusable, sensitive in ENTRIES:
        full = WORKSPACE / rel
        exists = "是" if full.exists() else "缺失"
        rows.append(
            {
                "path": rel,
                "type": typ,
                "purpose": purpose,
                "exists": exists,
                "deletable": deletable,
                "reusable": reusable,
                "sensitive": sensitive,
            }
        )
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["path", "type", "purpose", "exists", "deletable", "reusable", "sensitive"],
        )
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows → {path}")


if __name__ == "__main__":
    main()

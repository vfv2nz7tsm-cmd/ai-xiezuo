#!/usr/bin/env python3
"""检查 Cursor 冲刺 HTML 交付物结构质量（只读）。"""

from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]

BUSINESS_REPORT_EXCLUDE = (
    "Cursor冲刺",
    "Cursor质量门禁",
    "HTML成品人工验收",
)

LOCAL_NAV_GLOBS = (
    "暂存/Cursor冲刺成果验收_*/report.html",
    "暂存/Cursor冲刺低风险修复_*/report.html",
    "暂存/Cursor冲刺fixtures整理_*/report.html",
    "暂存/AI工作台本地工具入口_*.html",
    "暂存/HTML成品人工验收清单_*/checklist.html",
)

WORKSPACE_PREFIX = "/Users/sardguo/Desktop/AI工作台"

TITLE_RE = re.compile(r"<title[^>]*>([^<]+)</title>", re.I | re.S)
H1_RE = re.compile(r"<h1[^>]*>([^<]+)</h1>", re.I | re.S)
FILE_HREF_RE = re.compile(r"""href\s*=\s*['"](file://[^'"]+)['"]""", re.I)
SRC_LEAK_RE = re.compile(
    r"(Traceback \(most recent|SyntaxError:|undefined is not|<<<<<<< HEAD|import react|def main\()",
    re.I,
)


@dataclass
class Row:
    tier: str
    path: str
    status: str
    checks: str
    issues: str


def discover_deliverables(stamp: str) -> list[tuple[str, str]]:
    """返回 (tier, relative_path) 列表，路径相对 WORKSPACE。"""
    seen: set[str] = set()
    items: list[tuple[str, str]] = []

    staging = WORKSPACE / "暂存"
    if staging.exists():
        for p in sorted(staging.glob("*/report.html")):
            rel = p.relative_to(WORKSPACE).as_posix()
            if any(x in rel for x in BUSINESS_REPORT_EXCLUDE):
                continue
            if rel not in seen:
                seen.add(rel)
                items.append(("business", rel))

    for pattern in (
        "暂存/salary_lesson_detail_ui_patch_*/salary_lesson_detail_mock.html",
        "暂存/小麦课包预检_*/preflight_report.html",
    ):
        for p in sorted(WORKSPACE.glob(pattern)):
            rel = p.relative_to(WORKSPACE).as_posix()
            if rel not in seen:
                seen.add(rel)
                items.append(("business", rel))

    for pattern in LOCAL_NAV_GLOBS:
        for p in sorted(WORKSPACE.glob(pattern)):
            rel = p.relative_to(WORKSPACE).as_posix()
            if rel not in seen:
                seen.add(rel)
                items.append(("local_nav", rel))

    return items


def check_one(tier: str, rel_path: str) -> Row:
    path = WORKSPACE / rel_path
    issues: list[str] = []

    if not path.exists():
        return Row(tier, rel_path, "FAIL", "exists", "文件不存在")
    if path.stat().st_size == 0:
        return Row(tier, rel_path, "FAIL", "non_empty", "文件为空")

    text = path.read_text(encoding="utf-8", errors="replace")
    checks_passed = ["exists", "non_empty"]

    title_m = TITLE_RE.search(text)
    h1_m = H1_RE.search(text)
    if title_m or h1_m:
        checks_passed.append("title")
    else:
        issues.append("缺少 <title> 或 <h1>")

    if SRC_LEAK_RE.search(text):
        issues.append("疑似源码/堆栈泄露")
    else:
        checks_passed.append("no_leak")

    file_links = FILE_HREF_RE.findall(text)
    if tier == "business":
        if file_links:
            issues.append(f"含 file:// 外链 {len(file_links)} 处（业务报告不应有）")
        else:
            checks_passed.append("no_file_href")
    else:
        bad = [u for u in file_links if WORKSPACE_PREFIX not in u.replace("file://", "")]
        if bad:
            issues.append(f"file:// 指向工作区外: {len(bad)} 处")
        else:
            checks_passed.append("file_href_ok")

    status = "PASS" if not issues else "FAIL"
    return Row(tier, rel_path, status, ";".join(checks_passed), "; ".join(issues))


def main() -> int:
    parser = argparse.ArgumentParser(description="HTML 交付物检查")
    parser.add_argument(
        "--stamp",
        default=date.today().strftime("%Y%m%d"),
        help="日期戳（用于默认输出目录，交付物列表为动态发现）",
    )
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    stamp = args.stamp
    out_dir = args.out or (WORKSPACE / "暂存" / f"Cursor质量门禁_{stamp}")
    out_dir = out_dir.expanduser()
    if not out_dir.is_absolute():
        out_dir = WORKSPACE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    deliverables = discover_deliverables(stamp)
    rows = [check_one(tier, rel) for tier, rel in deliverables]
    csv_path = out_dir / "html_check.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["tier", "path", "status", "checks", "issues"])
        w.writeheader()
        for r in rows:
            w.writerow(
                {
                    "tier": r.tier,
                    "path": r.path,
                    "status": r.status,
                    "checks": r.checks,
                    "issues": r.issues,
                }
            )

    fail = sum(1 for r in rows if r.status == "FAIL")
    print(f"=== HTML 交付物检查 ===")
    print(f"stamp={stamp} · 检查: {len(rows)} · FAIL: {fail}")
    for r in rows:
        icon = "OK" if r.status == "PASS" else "FAIL"
        print(f"  [{icon}] {r.path}" + (f" — {r.issues}" if r.issues else ""))
    print(f"输出: {csv_path}")
    return 1 if fail else 0


if __name__ == "__main__":
    raise SystemExit(main())

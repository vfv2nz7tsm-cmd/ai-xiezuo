#!/usr/bin/env python3
"""扫描 Cursor 冲刺产物与 fixtures 中的敏感信息（只读，不写源文件）。"""

from __future__ import annotations

import argparse
import csv
import html
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

WORKSPACE = Path(__file__).resolve().parents[2]
DEFAULT_OUT = WORKSPACE / "暂存" / "Cursor质量门禁_20260701"

# 暂存/ 下本轮 Cursor 相关产物（目录名或文件前缀）
CURSOR_STAGING_MARKERS = (
    "Cursor冲刺",
    "HTML成品人工验收",
    "AI工作台本地工具入口_20260701",
    "日报课节明细催办包_20260701",
    "AI工作台巡检_20260701",
    "短视频周报录入",
    "小麦课包预检_20260701",
    "salary_lesson_detail_ui_patch_20260701",
    "课节明细导出催办操作清单_管恩惠_20260701",
    "cursor_worker_health_20260701",
)

SCAN_SUFFIXES = {
    ".html",
    ".htm",
    ".md",
    ".csv",
    ".json",
    ".txt",
    ".sh",
    ".py",
    ".log",
    ".tsv",
}

SKIP_DIR_NAMES = {
    "node_modules",
    "__pycache__",
    "归档",
    ".git",
    "sensitive_scan",  # 含故意植入完整号，仅手动 --fixtures 指向时扫描
}

# 完整大陆手机号（排除 138****5678 等脱敏）
PHONE_FULL_RE = re.compile(
    r"(?<![\d*])"
    r"(?:\+?86[-\s]?)?"
    r"(1[3-9])(?!(\*{4}))\d{9}"
    r"(?![\d*])"
)
PHONE_MASKED_OK_RE = re.compile(r"1\d{2}\*{3,5}\d{3,4}")

IDCARD_RE = re.compile(r"(?<!\d)\d{6}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)")

PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("api_key", "high", re.compile(r"(?i)(api[_-]?key|secret[_-]?key)\s*[:=]\s*['\"][^'\"]{12,}['\"]")),
    ("openai_sk", "high", re.compile(r"sk-[a-zA-Z0-9]{20,}")),
    ("aws_key", "high", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("bearer_token", "high", re.compile(r"Bearer\s+[a-zA-Z0-9._\-]{24,}")),
    ("webhook_url", "high", re.compile(r"https?://[^\s\"']*(?:webhook|hooks\.slack|discord\.com/api/webhooks)[^\s\"']*", re.I)),
    ("private_key_block", "high", re.compile(r"-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----")),
    ("salary_json_file", "medium", re.compile(r"salary[_-]?\d{4}.*\.json", re.I)),
    ("salary_payload", "medium", re.compile(r'"(?:base_salary|performance_bonus|net_pay|应发)"\s*:\s*\d')),
]

# 规约说明句中的 token/webhook 字样不算泄露
ALLOWLINE_RE = re.compile(
    r"(不得|禁止|不含|无\s*token|无\s*api\s*key|webhook/token|敏感信息|检查项|示例|样例|脱敏|mask)",
    re.I,
)


@dataclass
class Finding:
    severity: str
    category: str
    file: str
    line: int
    detail: str
    snippet: str


def under_cursor_staging(path: Path, staging: Path) -> bool:
    rel = path.relative_to(staging)
    parts = rel.parts
    if not parts:
        return False
    head = parts[0]
    if head.startswith(CURSOR_STAGING_MARKERS):
        return True
    if head == "missing_lesson_sessions_input.csv":
        return True
    if head == "missing_lesson_sessions_input.README.md":
        return True
    return False


def iter_scan_files(roots: list[Path]) -> Iterable[Path]:
    seen: set[Path] = set()
    for root in roots:
        if not root.exists():
            continue
        if root.is_file():
            candidates = [root]
        else:
            candidates = [p for p in root.rglob("*") if p.is_file()]
        for p in candidates:
            if any(part in SKIP_DIR_NAMES for part in p.parts):
                if "sensitive_scan" in p.parts and root.name == "sensitive_scan":
                    pass
                else:
                    continue
            if p.suffix.lower() not in SCAN_SUFFIXES and p.name not in (
                "missing_lesson_sessions_input.csv",
            ):
                continue
            rp = p.resolve()
            if rp in seen:
                continue
            seen.add(rp)
            yield p


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(WORKSPACE))
    except ValueError:
        return str(path)


def line_allowed(line: str, category: str) -> bool:
    if category in ("api_key", "bearer_token", "webhook_url") and ALLOWLINE_RE.search(line):
        return True
    if "webhook" in line.lower() and ("检查" in line or "不得" in line or "无 " in line):
        return True
    return False


def scan_phones(line: str, line_no: int, file: str, findings: list[Finding]) -> None:
    scrubbed = PHONE_MASKED_OK_RE.sub(" ", line)
    for m in PHONE_FULL_RE.finditer(scrubbed):
        findings.append(
            Finding(
                "high",
                "full_phone",
                file,
                line_no,
                f"疑似完整手机号: {m.group(0)[:3]}***",
                line.strip()[:120],
            )
        )


def scan_file(path: Path, scope: str) -> list[Finding]:
    findings: list[Finding] = []
    file_rel = rel(path)

    if path.suffix.lower() == ".json" and re.search(r"salary", path.name, re.I):
        findings.append(
            Finding(
                "medium",
                "salary_json_file",
                file_rel,
                0,
                f"发现薪酬 JSON 文件: {path.name}",
                "",
            )
        )

    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        findings.append(Finding("medium", "read_error", file_rel, 0, str(exc), ""))
        return findings

    for i, line in enumerate(text.splitlines(), 1):
        for cat, sev, pat in PATTERNS:
            if pat.search(line) and not line_allowed(line, cat):
                findings.append(
                    Finding(sev, cat, file_rel, i, cat, line.strip()[:120])
                )
        scan_phones(line, i, file_rel, findings)
        if IDCARD_RE.search(line):
            findings.append(
                Finding(
                    "high",
                    "id_card",
                    file_rel,
                    i,
                    "疑似身份证号",
                    line.strip()[:120],
                )
            )

    return findings


def collect_files(staging: Path, fixtures: Path, only_cursor: bool) -> list[Path]:
    files: list[Path] = []
    if fixtures.exists():
        files.extend(iter_scan_files([fixtures]))
    if staging.exists():
        if only_cursor:
            for p in iter_scan_files([staging]):
                if under_cursor_staging(p, staging):
                    files.append(p)
        else:
            files.extend(iter_scan_files([staging]))
    return files


def write_csv(path: Path, findings: list[Finding]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["severity", "category", "file", "line", "detail", "snippet", "scope"],
        )
        w.writeheader()
        for x in findings:
            w.writerow(
                {
                    "severity": x.severity,
                    "category": x.category,
                    "file": x.file,
                    "line": x.line,
                    "detail": x.detail,
                    "snippet": x.snippet,
                    "scope": "",
                }
            )


def render_html(findings: list[Finding], out_dir: Path, scanned: int) -> str:
    high = sum(1 for f in findings if f.severity == "high")
    med = sum(1 for f in findings if f.severity == "medium")
    rows = ""
    for i, f in enumerate(findings[:200], 1):
        rows += (
            f"<tr><td>{i}</td><td>{html.escape(f.severity)}</td>"
            f"<td>{html.escape(f.category)}</td><td><code>{html.escape(f.file)}</code></td>"
            f"<td class='num'>{f.line}</td><td>{html.escape(f.detail)}</td>"
            f"<td class='snip'>{html.escape(f.snippet)}</td></tr>"
        )
    status = "通过" if high == 0 else "未通过"
    color = "#16a34a" if high == 0 else "#dc2626"
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><title>敏感信息扫描 · Cursor 质量门禁</title>
<style>
body{{font-family:"PingFang SC",sans-serif;background:#f8fafc;margin:0;padding:24px 16px 48px;line-height:1.55}}
.wrap{{max-width:1000px;margin:0 auto}} h1{{font-size:22px}}
.meta{{color:#64748b;font-size:14px}} .badge{{display:inline-block;padding:6px 12px;border-radius:8px;
font-weight:700;color:#fff;background:{color};margin:12px 0}}
.card{{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:16px 18px;margin:16px 0}}
table{{width:100%;border-collapse:collapse;font-size:13px}} th,td{{border:1px solid #e2e8f0;padding:8px;text-align:left;vertical-align:top}}
th{{background:#f1f5f9}} .num{{text-align:right}} .snip{{color:#64748b;font-size:12px;max-width:220px;word-break:break-all}}
code{{font-size:11px}} .kpis{{display:flex;gap:12px;flex-wrap:wrap}} .k{{background:#f1f5f9;padding:10px 14px;border-radius:8px}}
</style></head><body><div class="wrap">
<h1>敏感信息扫描报告</h1>
<p class="meta">生成 {datetime.now():%Y-%m-%d %H:%M} · 扫描文件 {scanned} · 只读未改源文件</p>
<p class="badge">{status} · high={high} · medium={med}</p>
<div class="kpis">
<div class="k">扫描根<br><strong>暂存/Cursor* + fixtures/</strong></div>
<div class="k">规则<br><strong>密钥/token/完整手机号/身份证/薪酬JSON</strong></div>
</div>
<div class="card"><h2>发现项（前 200）</h2>
<table><thead><tr><th>#</th><th>严重度</th><th>类别</th><th>文件</th><th>行</th><th>说明</th><th>片段</th></tr></thead>
<tbody>{rows or "<tr><td colspan='7'>无</td></tr>"}</tbody></table></div>
<p class="meta">CSV: <code>{html.escape(str(out_dir / "sensitive_scan.csv"))}</code></p>
</div></body></html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Cursor 产物敏感信息扫描")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--staging", type=Path, default=WORKSPACE / "暂存")
    parser.add_argument("--fixtures", type=Path, default=WORKSPACE / "脚本" / "fixtures")
    args = parser.parse_args()

    out_dir = args.out.expanduser()
    if not out_dir.is_absolute():
        out_dir = WORKSPACE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    files = collect_files(args.staging, args.fixtures, only_cursor=True)
    all_findings: list[Finding] = []
    for fp in files:
        all_findings.extend(scan_file(fp, "cursor"))

    all_findings.sort(key=lambda f: (0 if f.severity == "high" else 1, f.file, f.line))

    csv_path = out_dir / "sensitive_scan.csv"
    write_csv(csv_path, all_findings)
    html_path = out_dir / "sensitive_scan_report.html"
    html_path.write_text(render_html(all_findings, out_dir, len(files)), encoding="utf-8")

    high = sum(1 for f in all_findings if f.severity == "high")
    print(f"=== 敏感信息扫描完成 ===")
    print(f"扫描文件: {len(files)}")
    print(f"发现: {len(all_findings)}（high={high}）")
    print(f"  - {csv_path}")
    print(f"  - {html_path}")
    return 1 if high > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())

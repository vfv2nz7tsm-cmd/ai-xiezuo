#!/usr/bin/env bash
# Cursor 冲刺第四波 · 本地质量门禁一键执行（不碰生产）
set -uo pipefail

WORKSPACE="/Users/sardguo/Desktop/AI工作台"
GATES="${WORKSPACE}/脚本/quality_gates"
STAMP="${CURSOR_GATE_STAMP:-$(date +%Y%m%d)}"
OUT="${WORKSPACE}/暂存/Cursor质量门禁_${STAMP}"
SMOKE="${WORKSPACE}/暂存/Cursor冲刺成果验收_20260701/run_cursor_tools_smoke.sh"
LOG="${OUT}/run_all.log"

mkdir -p "${OUT}"
: > "${LOG}"

cd "${WORKSPACE}"

slog() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "${LOG}"; }

declare -a STEPS=()
declare -a STATUSES=()
declare -a DETAILS=()

record_step() {
  local name="$1" status="$2" detail="$3"
  STEPS+=("${name}")
  STATUSES+=("${status}")
  DETAILS+=("${detail}")
  slog "[${status}] ${name} — ${detail}"
}

OVERALL="PASS"

# --- 1. py_compile ---
slog "=== 1/4 py_compile ==="
PY_SCRIPTS=(
  "脚本/jingrui_daily/build_missing_lesson_sessions_packet.py"
  "脚本/audit_ai_workbench_links.py"
  "脚本/audit_obsidian_vault.py"
  "脚本/marketing/short_video_weekly_intake.py"
  "脚本/xiaomai_course_package_preflight.py"
  "脚本/quality_gates/scan_sensitive_outputs.py"
  "脚本/quality_gates/check_html_deliverables.py"
)
PY_FAIL=0
for s in "${PY_SCRIPTS[@]}"; do
  if python3 -m py_compile "${s}" 2>>"${LOG}"; then
    slog "  OK  ${s}"
  else
    slog "  FAIL ${s}"
    ((PY_FAIL++)) || true
  fi
done
if [[ "${PY_FAIL}" -eq 0 ]]; then
  record_step "py_compile" "PASS" "${#PY_SCRIPTS[@]} scripts"
else
  record_step "py_compile" "FAIL" "${PY_FAIL} compile errors"
  OVERALL="FAIL"
fi

# --- 2. smoke v2 ---
slog "=== 2/4 smoke v2 ==="
if [[ -x "${SMOKE}" ]] || [[ -f "${SMOKE}" ]]; then
  if bash "${SMOKE}" >>"${LOG}" 2>&1; then
    record_step "smoke_v2" "PASS" "run_cursor_tools_smoke.sh exit 0"
  else
    record_step "smoke_v2" "FAIL" "run_cursor_tools_smoke.sh non-zero"
    OVERALL="FAIL"
  fi
else
  record_step "smoke_v2" "FAIL" "smoke script missing"
  OVERALL="FAIL"
fi

# --- 3. sensitive scan ---
slog "=== 3/4 sensitive scan ==="
if python3 "${GATES}/scan_sensitive_outputs.py" --out "${OUT}" >>"${LOG}" 2>&1; then
  record_step "sensitive_scan" "PASS" "no high-severity findings"
else
  record_step "sensitive_scan" "FAIL" "high-severity findings — see sensitive_scan.csv"
  OVERALL="FAIL"
fi

# --- 4. html check ---
slog "=== 4/4 html deliverables ==="
if python3 "${GATES}/check_html_deliverables.py" --out "${OUT}" --stamp "${STAMP}" >>"${LOG}" 2>&1; then
  record_step "html_check" "PASS" "all deliverables OK"
else
  record_step "html_check" "FAIL" "see html_check.csv"
  OVERALL="FAIL"
fi

# --- aggregate report ---
slog "=== aggregate reports ==="
python3 - "${OUT}" "${OVERALL}" <<'PY'
import csv
import html
import sys
from datetime import datetime
from pathlib import Path

out = Path(sys.argv[1])
overall = sys.argv[2]
now = datetime.now().strftime("%Y-%m-%d %H:%M")

issues = []

# sensitive
sens_path = out / "sensitive_scan.csv"
if sens_path.exists():
    with sens_path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("severity") == "high":
                issues.append({
                    "gate": "sensitive_scan",
                    "severity": "high",
                    "file": row.get("file", ""),
                    "line": row.get("line", ""),
                    "category": row.get("category", ""),
                    "detail": row.get("detail", ""),
                })

# html
html_path = out / "html_check.csv"
if html_path.exists():
    with html_path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("status") == "FAIL":
                issues.append({
                    "gate": "html_check",
                    "severity": "medium",
                    "file": row.get("path", ""),
                    "line": "",
                    "category": row.get("tier", ""),
                    "detail": row.get("issues", ""),
                })

# issues.csv
issues_csv = out / "issues.csv"
with issues_csv.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["gate", "severity", "file", "line", "category", "detail"])
    w.writeheader()
    w.writerows(issues)

# read step log from parent env via run_all.log tail - parse from quality_summary input
log_path = out / "run_all.log"
steps_html = ""
step_rows = []
for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
    if line.startswith("[") and "] [PASS]" in line or "] [FAIL]" in line:
        if "[PASS]" in line or "[FAIL]" in line:
            for tag in ("PASS", "FAIL"):
                if f"[{tag}]" in line:
                    rest = line.split(f"[{tag}]", 1)[1].strip()
                    parts = rest.split(" — ", 1)
                    name = parts[0]
                    detail = parts[1] if len(parts) > 1 else ""
                    step_rows.append((name, tag, detail))
                    break

seen = set()
for name, tag, detail in step_rows:
    key = (name, tag)
    if key in seen:
        continue
    seen.add(key)
    color = "#16a34a" if tag == "PASS" else "#dc2626"
    steps_html += f"<tr><td>{html.escape(name)}</td><td style='color:{color};font-weight:700'>{tag}</td><td>{html.escape(detail)}</td></tr>"

issue_rows = ""
for i, it in enumerate(issues[:100], 1):
    issue_rows += (
        f"<tr><td>{i}</td><td>{html.escape(it['gate'])}</td>"
        f"<td>{html.escape(it['severity'])}</td>"
        f"<td><code>{html.escape(it['file'])}</code></td>"
        f"<td>{html.escape(str(it['line']))}</td>"
        f"<td>{html.escape(it['category'])}</td>"
        f"<td>{html.escape(it['detail'])}</td></tr>"
    )

badge_color = "#16a34a" if overall == "PASS" else "#dc2626"
report = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><title>Cursor 质量门禁 · 20260701</title>
<style>
body{{font-family:"PingFang SC",sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:28px 16px 56px;line-height:1.55}}
.wrap{{max-width:960px;margin:0 auto}} h1{{font-size:24px;margin:0 0 8px}}
.meta{{color:#94a3b8;font-size:14px}} .badge{{display:inline-block;padding:8px 16px;border-radius:10px;
font-weight:800;font-size:18px;color:#fff;background:{badge_color};margin:16px 0}}
.card{{background:#1e293b;border:1px solid #334155;border-radius:14px;padding:18px 20px;margin:18px 0}}
h2{{font-size:16px;margin:0 0 12px;color:#f1f5f9}} table{{width:100%;border-collapse:collapse;font-size:13px}}
th,td{{border:1px solid #334155;padding:8px 10px;text-align:left;vertical-align:top}}
th{{background:#0f172a;color:#94a3b8}} code{{font-size:11px;color:#7dd3fc}}
ul{{margin:8px 0;padding-left:20px;color:#cbd5e1}}
a{{color:#38bdf8}}
</style></head><body><div class="wrap">
<h1>Cursor 冲刺 · 质量门禁总报告</h1>
<p class="meta">生成 {now} · 工作区 {html.escape(str(out.parent.parent))} · 不碰生产</p>
<p class="badge">总体 {overall}</p>

<div class="card"><h2>门禁步骤</h2>
<table><thead><tr><th>步骤</th><th>状态</th><th>说明</th></tr></thead>
<tbody>{steps_html}</tbody></table></div>

<div class="card"><h2>问题汇总（{len(issues)} 项）</h2>
<table><thead><tr><th>#</th><th>门禁</th><th>严重度</th><th>文件</th><th>行</th><th>类别</th><th>说明</th></tr></thead>
<tbody>{issue_rows or "<tr><td colspan='7'>无</td></tr>"}</tbody></table></div>

<div class="card"><h2>产出文件</h2>
<ul>
<li><code>sensitive_scan.csv</code> · 隐私扫描明细</li>
<li><code>sensitive_scan_report.html</code> · 隐私扫描 HTML</li>
<li><code>html_check.csv</code> · HTML 交付物检查</li>
<li><code>issues.csv</code> · 合并问题清单</li>
<li><code>quality_summary.md</code> · Markdown 摘要</li>
<li><code>run_all.log</code> · 完整执行日志</li>
</ul></div>
</div></body></html>"""

(out / "report.html").write_text(report, encoding="utf-8")

# quality_summary.md
lines = [
    "# Cursor 质量门禁摘要",
    "",
    f"- **时间**: {now}",
    f"- **总体**: **{overall}**",
    "",
    "## 步骤",
    "",
]
for name, tag, detail in step_rows:
    if name in ("py_compile", "smoke_v2", "sensitive_scan", "html_check"):
        lines.append(f"- {name}: **{tag}** — {detail}")
lines += [
    "",
    f"## 问题数: {len(issues)}",
    "",
]
if issues:
    lines.append("| 门禁 | 严重度 | 文件 | 说明 |")
    lines.append("|------|--------|------|------|")
    for it in issues[:50]:
        lines.append(f"| {it['gate']} | {it['severity']} | `{it['file']}` | {it['detail'][:80]} |")
else:
    lines.append("无 open 问题。")
lines += [
    "",
    "## 验证命令",
    "",
    "```bash",
    "bash 脚本/quality_gates/run_all_local_checks.sh",
    "```",
    "",
]
(out / "quality_summary.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {out / 'report.html'}")
print(f"Wrote {out / 'quality_summary.md'}")
print(f"Wrote {issues_csv}")
PY

slog "=== DONE: ${OVERALL} ==="
echo ""
echo "=========================================="
echo " Cursor 质量门禁: ${OVERALL}"
echo " 报告: ${OUT}/report.html"
echo " 摘要: ${OUT}/quality_summary.md"
echo "=========================================="

if [[ "${OVERALL}" == "PASS" ]]; then
  exit 0
else
  exit 1
fi

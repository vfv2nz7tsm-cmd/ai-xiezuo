#!/usr/bin/env python3
"""6 月课节明细补填催办包生成器（纯本地，不连生产）。

默认读取 脚本/fixtures/lesson_sessions/missing_lesson_sessions_input.csv，输出到 暂存/日报课节明细催办包_YYYYMMDD/。
输入不存在时在 fixtures 目录生成 sample，不报错退出。
"""

from __future__ import annotations

import argparse
import csv
import html
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import quote

WORKSPACE = Path(__file__).resolve().parents[2]
FIXTURES_DIR = WORKSPACE / "脚本" / "fixtures" / "lesson_sessions"
DEFAULT_INPUT = FIXTURES_DIR / "missing_lesson_sessions_input.csv"
INPUT_README = FIXTURES_DIR / "README.md"

CSV_FIELDS = [
    "campus",
    "name",
    "role",
    "report_date",
    "status",
    "missing_reason",
    "amended_url",
]

SAMPLE_ROWS = [
    {
        "campus": "一中校区",
        "name": "示例教练甲",
        "role": "coach",
        "report_date": "2026-06-28",
        "status": "missing_lesson_sessions",
        "missing_reason": "payload 无 lesson_sessions",
        "amended_url": "",
    },
    {
        "campus": "一中校区",
        "name": "示例教练甲",
        "role": "coach",
        "report_date": "2026-06-25",
        "status": "missing_lesson_sessions",
        "missing_reason": "lesson_sessions 为空数组",
        "amended_url": "",
    },
    {
        "campus": "十二小校区",
        "name": "示例教练乙",
        "role": "coach",
        "report_date": "2026-06-27",
        "status": "missing_lesson_sessions",
        "missing_reason": "payload 无 lesson_sessions",
        "amended_url": "",
    },
    {
        "campus": "十二小校区",
        "name": "示例教练乙",
        "role": "coach",
        "report_date": "2026-06-26",
        "status": "missing_lesson_sessions",
        "missing_reason": "payload 无 lesson_sessions",
        "amended_url": "",
    },
    {
        "campus": "十二小校区",
        "name": "示例教练乙",
        "role": "coach",
        "report_date": "2026-06-24",
        "status": "missing_lesson_sessions",
        "missing_reason": "lesson_sessions 为空数组",
        "amended_url": "",
    },
    {
        "campus": "阅海校区",
        "name": "示例教练丙",
        "role": "coach",
        "report_date": "2026-06-29",
        "status": "missing_lesson_sessions",
        "missing_reason": "payload 无 lesson_sessions",
        "amended_url": "",
    },
    {
        "campus": "阅海校区",
        "name": "示例教练丁",
        "role": "coach",
        "report_date": "2026-06-30",
        "status": "missing_lesson_sessions",
        "missing_reason": "payload 无 lesson_sessions",
        "amended_url": "",
    },
]


@dataclass
class Record:
    campus: str
    name: str
    role: str
    report_date: str
    status: str
    missing_reason: str
    amended_url: str

    @property
    def coach_key(self) -> str:
        return f"{self.campus}|{self.name}"

    def fill_amended_url(self) -> str:
        if self.amended_url.strip():
            return self.amended_url.strip()
        q = quote(self.campus, safe="")
        n = quote(self.name, safe="")
        return (
            f"https://jrsport.cn/coach.html?date={self.report_date}"
            f"&campus={q}&name={n}"
        )


def slug(text: str) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", text.strip())
    return s.strip("_") or "unknown"


def ensure_input(input_path: Path) -> bool:
    """若输入不存在则写 sample + README，返回是否刚创建 sample。"""
    if input_path.exists():
        return False

    input_path.parent.mkdir(parents=True, exist_ok=True)
    with input_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for row in SAMPLE_ROWS:
            row = dict(row)
            row["amended_url"] = (
                f"https://jrsport.cn/coach.html?date={row['report_date']}"
                f"&campus={quote(row['campus'], safe='')}"
                f"&name={quote(row['name'], safe='')}"
            )
            writer.writerow(row)

    INPUT_README.write_text(
        """# missing_lesson_sessions_input.csv 说明

## 用途

供 `脚本/jingrui_daily/build_missing_lesson_sessions_packet.py` 生成本地催办包（HTML / 分校区 CSV / 话术）。

**本文件不含真实薪资或手机号；请用脱敏导出替换 sample。**

## 字段

| 字段 | 说明 |
|------|------|
| campus | 校区名 |
| name | 教练姓名 |
| role | 建议填 `coach` |
| report_date | 日报日期 YYYY-MM-DD |
| status | 如 `missing_lesson_sessions` |
| missing_reason | 缺明细原因简述 |
| amended_url | 补填链接（可空，脚本自动生成 coach.html 链接） |

## 如何用只读方式从生产导出（人工执行，勿把密钥写入本机）

1. 登录生产服务器只读会话（需已有授权）。
2. 在服务器上对 `data/reports.sqlite3` 执行只读查询，**不要**把数据库文件长期拷到本机仓库。

示例 SQL（在服务器上执行，结果重定向为 CSV 后下载到本机 `暂存/`）：

```sql
SELECT
  campus,
  name,
  'coach' AS role,
  date AS report_date,
  'missing_lesson_sessions' AS status,
  'payload 无 lesson_sessions 或为空' AS missing_reason,
  '' AS amended_url
FROM reports
WHERE type = 'coach'
  AND date LIKE '2026-06-%'
  AND (
    payload_json IS NULL
    OR payload_json NOT LIKE '%lesson_sessions%'
    OR payload_json LIKE '%"lesson_sessions":[]%'
    OR payload_json LIKE '%"lesson_sessions": null%'
  )
ORDER BY campus, name, date;
```

3. 将导出 CSV 列名对齐上表，保存为 `暂存/missing_lesson_sessions_input.csv`，运行时：

```bash
python3 脚本/jingrui_daily/build_missing_lesson_sessions_packet.py \\
  --input 暂存/missing_lesson_sessions_input.csv
```

默认 smoke/样例使用 `脚本/fixtures/lesson_sessions/missing_lesson_sessions_input.csv`。

## 参考口径

- 2026-06-27 生产实查：6 月教练日报 470 条中约 283 条缺 `lesson_sessions`（见 `00-每日入口/开放待办核验_20260627.md`）。
- 缺明细会导致课节课时费按 0 计，影响薪酬复核。
""",
        encoding="utf-8",
    )
    return True


def load_records(input_path: Path) -> tuple[list[Record], int]:
    records: list[Record] = []
    skipped = 0
    with input_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            if not any((raw.get(k) or "").strip() for k in CSV_FIELDS):
                continue
            campus = (raw.get("campus") or "").strip()
            name = (raw.get("name") or "").strip()
            report_date = (raw.get("report_date") or "").strip()
            if not (campus and name and report_date):
                skipped += 1
                continue
            rec = Record(
                campus=campus,
                name=name,
                role=(raw.get("role") or "coach").strip(),
                report_date=report_date,
                status=(raw.get("status") or "missing_lesson_sessions").strip(),
                missing_reason=(raw.get("missing_reason") or "").strip(),
                amended_url=(raw.get("amended_url") or "").strip(),
            )
            records.append(rec)
    return records, skipped


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in CSV_FIELDS})


def records_to_rows(records: list[Record]) -> list[dict]:
    return [
        {
            "campus": r.campus,
            "name": r.name,
            "role": r.role,
            "report_date": r.report_date,
            "status": r.status,
            "missing_reason": r.missing_reason,
            "amended_url": r.fill_amended_url(),
        }
        for r in records
    ]


def campus_stats(records: list[Record]) -> list[tuple[str, int, int]]:
    by_campus: dict[str, set[str]] = defaultdict(set)
    counts: Counter[str] = Counter()
    for r in records:
        counts[r.campus] += 1
        by_campus[r.campus].add(r.name)
    return [
        (campus, counts[campus], len(by_campus[campus]))
        for campus in sorted(counts, key=lambda c: (-counts[c], c))
    ]


def coach_stats(records: list[Record]) -> list[tuple[str, str, int]]:
    counts: Counter[str] = Counter()
    for r in records:
        counts[r.coach_key] += 1
    rows = []
    for key, cnt in counts.most_common():
        campus, name = key.split("|", 1)
        rows.append((campus, name, cnt))
    return rows


def priority_list(coach_rows: list[tuple[str, str, int]], top_n: int = 15) -> list[tuple[str, str, int]]:
    return coach_rows[:top_n]


def build_group_message(campus: str, campus_records: list[Record]) -> str:
    by_coach: dict[str, list[str]] = defaultdict(list)
    for r in campus_records:
        by_coach[r.name].append(r.report_date)
    lines = [
        f"【课节明细补填】{campus}",
        "",
        "各位教练好，6 月薪酬核算需要完整的课节明细（班级、人数、补课等）。",
        "以下日期仍缺 lesson_sessions，请在 7 月 5 日前补填，避免课时费按 0 影响工资：",
        "",
    ]
    for name in sorted(by_coach):
        dates = ", ".join(sorted(by_coach[name]))
        lines.append(f"· {name}：{dates}")
    lines += [
        "",
        "操作：企微打开 https://jrsport.cn/coach.html → 选择历史日期 → 补全课节明细 → 保存。",
        "或在 entry 页「日报核对」点对应日期「去修改」。",
        "",
        "谢谢配合！",
    ]
    return "\n".join(lines)


def build_personal_message(campus: str, name: str, dates: list[str]) -> str:
    ds = "、".join(sorted(dates))
    return (
        f"【课节明细补填】{name}（{campus}）\n\n"
        f"你 6 月以下日期教练日报仍缺课节明细：{ds}。\n"
        f"请在 7 月 5 日前补全，否则该日课节课时费可能按 0 计入薪酬。\n\n"
        f"入口：https://jrsport.cn/coach.html\n"
        f"（选择同一历史日期后，在课节明细区补填班级/人数等信息并保存）\n\n"
        f"如有疑问请联系校区校长或总部运营。"
    )


def render_html(
    out_dir: Path,
    records: list[Record],
    campus_rows: list[tuple[str, int, int]],
    coach_rows: list[tuple[str, str, int]],
    priority: list[tuple[str, str, int]],
    group_messages: dict[str, str],
    personal_messages: list[tuple[str, str, str]],
    created_sample: bool,
    input_path: Path,
    skipped_rows: int = 0,
) -> str:
    total = len(records)
    month_hint = "2026-06" if records else "—"
    sample_note = (
        "<p class='warn'>⚠️ 当前使用 <strong>sample 输入</strong>，请用真实只读导出 CSV 替换后再生成正式催办包。</p>"
        if created_sample
        else ""
    )
    skipped_note = (
        f"<p class='warn'>⚠️ 输入中有 <strong>{skipped_rows}</strong> 行因缺 campus/name/report_date 被跳过，请核对 CSV。</p>"
        if skipped_rows > 0
        else ""
    )

    campus_table = "".join(
        f"<tr><td>{html.escape(c)}</td><td class='num'>{n}</td><td class='num'>{p}</td></tr>"
        for c, n, p in campus_rows
    )
    coach_table = "".join(
        f"<tr><td>{html.escape(c)}</td><td>{html.escape(n)}</td><td class='num'>{cnt}</td></tr>"
        for c, n, cnt in coach_rows
    )
    priority_table = "".join(
        f"<tr><td>{i}</td><td>{html.escape(c)}</td><td>{html.escape(n)}</td>"
        f"<td class='num'>{cnt}</td></tr>"
        for i, (c, n, cnt) in enumerate(priority, 1)
    )

    group_blocks = "".join(
        f"<div class='msg-block'><h3>{html.escape(campus)}</h3>"
        f"<pre>{html.escape(msg)}</pre></div>"
        for campus, msg in sorted(group_messages.items())
    )
    personal_blocks = "".join(
        f"<div class='msg-block'><h3>{html.escape(name)} · {html.escape(campus)}</h3>"
        f"<pre>{html.escape(msg)}</pre></div>"
        for campus, name, msg in personal_messages
    )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>6月课节明细补填催办包 · {date.today():%Y-%m-%d}</title>
<style>
  :root {{ --brand:#c2410c; --bg:#f8fafc; --fg:#0f172a; --muted:#64748b; --border:#e2e8f0; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:"PingFang SC","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--fg); line-height:1.6; padding:24px 16px 48px; }}
  .wrap {{ max-width:960px; margin:0 auto; }}
  h1 {{ font-size:clamp(22px,4vw,28px); margin-bottom:8px; }}
  .meta {{ color:var(--muted); font-size:14px; margin-bottom:20px; }}
  .card {{ background:#fff; border:1px solid var(--border); border-radius:14px; padding:20px 22px; margin-bottom:16px; }}
  h2 {{ font-size:16px; margin-bottom:12px; border-left:4px solid var(--brand); padding-left:10px; }}
  .kpi {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:12px; }}
  .kpi div {{ background:#fff7ed; border:1px solid #fed7aa; border-radius:10px; padding:14px; }}
  .kpi .lbl {{ font-size:12px; color:var(--muted); }}
  .kpi .val {{ font-size:28px; font-weight:700; color:var(--brand); font-variant-numeric:tabular-nums; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  th,td {{ border:1px solid var(--border); padding:8px 10px; text-align:left; }}
  th {{ background:#f1f5f9; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; font-weight:600; }}
  .warn {{ background:#fef3c7; border:1px solid #fcd34d; color:#92400e; padding:12px 14px; border-radius:10px; margin-bottom:16px; font-size:14px; }}
  .msg-block {{ margin:12px 0; }}
  .msg-block h3 {{ font-size:14px; margin-bottom:6px; color:var(--muted); }}
  pre {{ background:#0f172a; color:#e2e8f0; padding:14px; border-radius:10px; white-space:pre-wrap; font-size:13px; line-height:1.55; overflow:auto; }}
  .files {{ font-size:13px; color:var(--muted); }}
  .files code {{ background:#f1f5f9; padding:2px 6px; border-radius:4px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>6 月课节明细补填催办包</h1>
  <p class="meta">生成日期 {date.today():%Y-%m-%d} · 输入 {html.escape(str(input_path))} · 统计月份约 {month_hint}</p>
  {sample_note}
  {skipped_note}
  <div class="kpi card">
    <div><div class="lbl">总缺失条数</div><div class="val">{total}</div></div>
    <div><div class="lbl">涉及校区</div><div class="val">{len(campus_rows)}</div></div>
    <div><div class="lbl">涉及教练</div><div class="val">{len(coach_rows)}</div></div>
    <div><div class="lbl">优先催办（Top）</div><div class="val">{len(priority)}</div></div>
  </div>

  <div class="card">
    <h2>按校区统计</h2>
    <table>
      <thead><tr><th>校区</th><th>缺明细条数</th><th>涉及教练人数</th></tr></thead>
      <tbody>{campus_table or "<tr><td colspan='3'>无数据</td></tr>"}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>按教练统计（缺明细条数降序）</h2>
    <table>
      <thead><tr><th>校区</th><th>教练</th><th>缺明细天数</th></tr></thead>
      <tbody>{coach_table or "<tr><td colspan='3'>无数据</td></tr>"}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>优先催办名单（缺明细 ≥ 2 天或 Top 15）</h2>
    <table>
      <thead><tr><th>#</th><th>校区</th><th>教练</th><th>缺明细天数</th></tr></thead>
      <tbody>{priority_table or "<tr><td colspan='4'>无数据</td></tr>"}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>企微可复制话术 · 按校区群发</h2>
    {group_blocks or "<p>无数据</p>"}
  </div>

  <div class="card">
    <h2>企微可复制话术 · 优先个人催办</h2>
    {personal_blocks or "<p>无数据</p>"}
  </div>

  <div class="card files">
    <h2>本包输出文件</h2>
    <ul>
      <li><code>report.html</code> — 本报告</li>
      <li><code>messages.md</code> — 话术 Markdown 备份</li>
      <li><code>缺明细_按校区/*.csv</code> — 分校区明细</li>
      <li><code>缺明细_按教练/*.csv</code> — 分教练明细</li>
      <li><code>缺明细_全量.csv</code> — 全量清单</li>
    </ul>
    <p style="margin-top:10px">目录：<code>{html.escape(str(out_dir))}</code></p>
  </div>
</div>
</body>
</html>"""
    return doc


def write_messages_md(
    path: Path,
    group_messages: dict[str, str],
    personal_messages: list[tuple[str, str, str]],
    priority: list[tuple[str, str, int]],
) -> None:
    lines = [
        "# 6 月课节明细补填 · 企微催办话术",
        "",
        f"> 生成日期 {date.today():%Y-%m-%d}。复制对应区块到企微群或私聊发送。",
        "",
        "## 优先催办名单",
        "",
        "| # | 校区 | 教练 | 缺明细天数 |",
        "|---|------|------|------------|",
    ]
    for i, (c, n, cnt) in enumerate(priority, 1):
        lines.append(f"| {i} | {c} | {n} | {cnt} |")
    lines += ["", "---", "", "## 按校区群发", ""]
    for campus, msg in sorted(group_messages.items()):
        lines += [f"### {campus}", "", "```", msg, "```", ""]
    lines += ["---", "", "## 优先个人私聊", ""]
    for campus, name, msg in personal_messages:
        lines += [f"### {name} · {campus}", "", "```", msg, "```", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 6 月课节明细补填催办包（本地）")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="输入 CSV 路径")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="输出目录（默认 暂存/日报课节明细催办包_YYYYMMDD）",
    )
    args = parser.parse_args()

    input_path: Path = args.input.expanduser()
    if not input_path.is_absolute():
        input_path = WORKSPACE / input_path

    created_sample = ensure_input(input_path)
    if created_sample:
        print(f"[info] 输入不存在，已生成 sample：{input_path}")
        print(f"[info] 输入说明：{INPUT_README}")

    records, skipped = load_records(input_path)
    if not records:
        print("[warn] CSV 无有效行，仍将生成空包")
    if skipped:
        print(f"[warn] 跳过无效行：{skipped}（缺 campus/name/report_date）")

    stamp = date.today().strftime("%Y%m%d")
    out_dir = args.output_dir or (WORKSPACE / "暂存" / f"日报课节明细催办包_{stamp}")
    out_dir = out_dir.expanduser()
    if not out_dir.is_absolute():
        out_dir = WORKSPACE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    all_rows = records_to_rows(records)
    write_csv(out_dir / "缺明细_全量.csv", all_rows)

    by_campus: dict[str, list[Record]] = defaultdict(list)
    by_coach: dict[str, list[Record]] = defaultdict(list)
    for r in records:
        by_campus[r.campus].append(r)
        by_coach[r.coach_key].append(r)

    campus_dir = out_dir / "缺明细_按校区"
    coach_dir = out_dir / "缺明细_按教练"
    for campus, items in sorted(by_campus.items()):
        write_csv(campus_dir / f"{slug(campus)}.csv", records_to_rows(items))
    for key, items in sorted(by_coach.items()):
        campus, name = key.split("|", 1)
        write_csv(coach_dir / f"{slug(campus)}_{slug(name)}.csv", records_to_rows(items))

    campus_rows = campus_stats(records)
    coach_rows = coach_stats(records)
    priority = [row for row in coach_rows if row[2] >= 2][:15]
    if len(priority) < min(15, len(coach_rows)):
        seen = {f"{c}|{n}" for c, n, _ in priority}
        for row in coach_rows:
            if len(priority) >= 15:
                break
            if f"{row[0]}|{row[1]}" not in seen:
                priority.append(row)
                seen.add(f"{row[0]}|{row[1]}")

    group_messages = {
        campus: build_group_message(campus, items) for campus, items in by_campus.items()
    }
    personal_messages: list[tuple[str, str, str]] = []
    for campus, name, _ in priority:
        dates = sorted(r.report_date for r in by_coach[f"{campus}|{name}"])
        personal_messages.append((campus, name, build_personal_message(campus, name, dates)))

    report_path = out_dir / "report.html"
    report_path.write_text(
        render_html(
            out_dir,
            records,
            campus_rows,
            coach_rows,
            priority,
            group_messages,
            personal_messages,
            created_sample,
            input_path,
            skipped,
        ),
        encoding="utf-8",
    )
    write_messages_md(out_dir / "messages.md", group_messages, personal_messages, priority)

    print("=== 课节明细催办包生成完成 ===")
    print(f"输入：{input_path}")
    print(f"输出目录：{out_dir}")
    print(f"  - {report_path.name}")
    print(f"  - messages.md")
    print(f"  - 缺明细_全量.csv")
    print(f"  - 缺明细_按校区/ ({len(by_campus)} 个文件)")
    print(f"  - 缺明细_按教练/ ({len(by_coach)} 个文件)")
    print(f"总缺失条数：{len(records)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

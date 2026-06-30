from __future__ import annotations

import csv
import html
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


OLD_PATH = Path("/Users/sardguo/Downloads/体培累计净利润.xlsx")
NEW_PATH = Path("/Users/sardguo/Downloads/体培累计净利润6.30.xlsx")
OUT_DIR = Path("/Users/sardguo/Desktop/AI工作台/暂存/体培累计净利润差异分析_20260630")

METRIC_ROWS = {
    4: "消课收入",
    5: "经营成本",
    6: "平台成本分摊",
    7: "租金成本",
    8: "运营毛利",
    9: "长期待摊费用",
    10: "税金",
    11: "净利润",
    12: "净利润率",
}

RAW_INPUT_ROWS = {4, 5, 6, 7}
DERIVED_ROWS = {8, 9, 10, 11, 12}


@dataclass
class CellDiff:
    sheet: str
    address: str
    label: str
    old_value: Any
    new_value: Any
    delta: float | None
    old_formula: Any
    new_formula: Any
    diff_type: str


def as_num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def fmt_num(value: Any, digits: int = 2) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        return f"{value:,.{digits}f}"
    return str(value)


def fmt_delta(value: float | None, digits: int = 2) -> str:
    if value is None:
        return ""
    sign = "+" if value > 0 else ""
    return f"{sign}{value:,.{digits}f}"


def pct(value: Any) -> str:
    if isinstance(value, (int, float)):
        return f"{value * 100:.2f}%"
    return str(value)


def row_label(ws, row: int, col: int) -> str:
    metric = METRIC_ROWS.get(row)
    if row == 3:
        return "校区名称"
    if metric and col >= 2:
        campus = ws.cell(3, col).value or "公司整体"
        return f"{metric} / {campus}"
    return str(ws.cell(row, 1).value or ws.cell(row, 2).value or "")


def diff_type(row: int, formula_changed: bool, value_changed: bool) -> str:
    if row in RAW_INPUT_ROWS:
        return "源头输入值变化"
    if formula_changed and value_changed:
        return "公式口径变化并影响结果"
    if formula_changed:
        return "公式口径变化"
    if row in DERIVED_ROWS and value_changed:
        return "公式传导结果变化"
    return "结构/文本变化"


def collect_diffs() -> list[CellDiff]:
    old_values = load_workbook(OLD_PATH, data_only=True)
    new_values = load_workbook(NEW_PATH, data_only=True)
    old_formulas = load_workbook(OLD_PATH, data_only=False)
    new_formulas = load_workbook(NEW_PATH, data_only=False)

    diffs: list[CellDiff] = []
    for sheet in old_values.sheetnames:
        old_ws_v = old_values[sheet]
        new_ws_v = new_values[sheet]
        old_ws_f = old_formulas[sheet]
        new_ws_f = new_formulas[sheet]
        max_row = max(old_ws_v.max_row, new_ws_v.max_row)
        max_col = max(old_ws_v.max_column, new_ws_v.max_column)
        for row in range(1, max_row + 1):
            for col in range(1, max_col + 1):
                ov = old_ws_v.cell(row, col).value
                nv = new_ws_v.cell(row, col).value
                of = old_ws_f.cell(row, col).value
                nf = new_ws_f.cell(row, col).value
                if ov == nv and of == nf:
                    continue
                old_num = as_num(ov)
                new_num = as_num(nv)
                delta = None if old_num is None or new_num is None else new_num - old_num
                diffs.append(
                    CellDiff(
                        sheet=sheet,
                        address=f"{get_column_letter(col)}{row}",
                        label=row_label(new_ws_v, row, col),
                        old_value=ov,
                        new_value=nv,
                        delta=delta,
                        old_formula=of if isinstance(of, str) and of.startswith("=") else "",
                        new_formula=nf if isinstance(nf, str) and nf.startswith("=") else "",
                        diff_type=diff_type(row, of != nf, ov != nv),
                    )
                )
    return diffs


def read_2026_table(path: Path) -> dict[str, dict[str, Any]]:
    wb = load_workbook(path, data_only=True)
    ws = wb["2026"]
    table: dict[str, dict[str, Any]] = {}
    for col in range(2, ws.max_column + 1):
        campus = ws.cell(3, col).value
        if not campus:
            continue
        table[str(campus)] = {metric: ws.cell(row, col).value for row, metric in METRIC_ROWS.items()}
    return table


def company_summary(old_table: dict[str, dict[str, Any]], new_table: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for metric in METRIC_ROWS.values():
        old = old_table["公司整体"][metric]
        new = new_table["公司整体"][metric]
        delta = None
        if isinstance(old, (int, float)) and isinstance(new, (int, float)):
            delta = new - old
        rows.append({"指标": metric, "旧表": old, "6.30表": new, "差异": delta})
    return rows


def campus_net_profit(old_table: dict[str, dict[str, Any]], new_table: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    ordered = ["吴忠万达", "一中", "十二小", "二中", "实验二小", "极速游隼", "湖畔", "十七小/中海", "阅海"]
    old_key = {
        "十七小/中海": "十七小",
    }
    new_key = {
        "十七小/中海": "中海",
    }
    rows = []
    for name in ordered:
        ok = old_key.get(name, name)
        nk = new_key.get(name, name)
        old = old_table.get(ok, {}).get("净利润")
        new = new_table.get(nk, {}).get("净利润")
        delta = new - old if isinstance(old, (int, float)) and isinstance(new, (int, float)) else None
        note = "列名已由十七小改为中海，不建议当作同一校区同比" if name == "十七小/中海" else ""
        rows.append({"校区": name, "旧表净利润": old, "6.30表净利润": new, "差异": delta, "备注": note})
    return rows


def raw_input_changes(old_table: dict[str, dict[str, Any]], new_table: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    campus_pairs = [
        ("吴忠万达", "吴忠万达", "吴忠万达"),
        ("一中", "一中", "一中"),
        ("十二小", "十二小", "十二小"),
        ("二中", "二中", "二中"),
        ("实验二小", "实验二小", "实验二小"),
        ("极速游隼", "极速游隼", "极速游隼"),
        ("湖畔", "湖畔", "湖畔"),
        ("十七小/中海", "十七小", "中海"),
        ("阅海", "阅海", "阅海"),
    ]
    metrics = ["消课收入", "经营成本", "平台成本分摊", "租金成本"]
    rows = []
    for label, ok, nk in campus_pairs:
        for metric in metrics:
            old = old_table.get(ok, {}).get(metric)
            new = new_table.get(nk, {}).get(metric)
            delta = new - old if isinstance(old, (int, float)) and isinstance(new, (int, float)) else None
            rows.append({"校区": label, "指标": metric, "旧表": old, "6.30表": new, "差异": delta})
    return rows


def contribution_rows(summary: list[dict[str, Any]]) -> list[dict[str, Any]]:
    delta = {row["指标"]: row["差异"] for row in summary}
    return [
        {"来源": "消课收入减少", "对净利润影响": delta["消课收入"], "说明": "收入下降直接压低利润"},
        {"来源": "经营成本减少", "对净利润影响": -delta["经营成本"], "说明": "成本下降抬高利润，是最大来源"},
        {"来源": "平台成本分摊减少", "对净利润影响": -delta["平台成本分摊"], "说明": "费用下降抬高利润"},
        {"来源": "租金成本增加", "对净利润影响": -delta["租金成本"], "说明": "租金增加压低利润"},
        {"来源": "长期待摊减少", "对净利润影响": -delta["长期待摊费用"], "说明": "J列摊销公式从十七小口径改为中海口径"},
        {"来源": "税金减少", "对净利润影响": -delta["税金"], "说明": "税金随收入门槛和校区分布变化"},
    ]


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_xlsx(path: Path, sheets: dict[str, list[dict[str, Any]]]) -> None:
    wb = Workbook()
    default = wb.active
    wb.remove(default)
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(color="FFFFFF", bold=True)
    delta_good = PatternFill("solid", fgColor="E2F0D9")
    delta_bad = PatternFill("solid", fgColor="FCE4D6")
    for sheet_name, rows in sheets.items():
        ws = wb.create_sheet(sheet_name[:31])
        if not rows:
            continue
        headers = list(rows[0].keys())
        ws.append(headers)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")
        for row in rows:
            ws.append([row.get(h) for h in headers])
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 2, 10), 42)
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, (int, float)):
                    cell.number_format = "0.00"
                if ws.cell(1, cell.column).value in {"差异", "对净利润影响"} and isinstance(cell.value, (int, float)):
                    cell.fill = delta_good if cell.value >= 0 else delta_bad
    wb.save(path)


def html_table(rows: list[dict[str, Any]], num_cols: set[str] | None = None, max_rows: int | None = None) -> str:
    num_cols = num_cols or set()
    shown = rows[:max_rows] if max_rows else rows
    if not shown:
        return "<p>无差异。</p>"
    headers = list(shown[0].keys())
    out = ["<table><thead><tr>"]
    out.extend(f"<th>{html.escape(h)}</th>" for h in headers)
    out.append("</tr></thead><tbody>")
    for row in shown:
        out.append("<tr>")
        for h in headers:
            value = row.get(h)
            cls = ""
            text = ""
            if h in num_cols and isinstance(value, (int, float)):
                text = fmt_delta(value) if h in {"差异", "对净利润影响"} else fmt_num(value)
                cls = "num " + ("pos" if value > 0 else "neg" if value < 0 else "")
            else:
                text = "" if value is None else str(value)
                if isinstance(value, (int, float)):
                    text = fmt_num(value)
                    cls = "num"
            out.append(f"<td class=\"{cls}\">{html.escape(text)}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def write_html(path: Path, summary: list[dict[str, Any]], contributions: list[dict[str, Any]], campus_rows: list[dict[str, Any]], raw_rows: list[dict[str, Any]], diffs: list[CellDiff]) -> None:
    old_table = read_2026_table(OLD_PATH)
    new_table = read_2026_table(NEW_PATH)
    diff_counts: dict[str, int] = {}
    for d in diffs:
        diff_counts[d.diff_type] = diff_counts.get(d.diff_type, 0) + 1
    source_diffs = [d for d in diffs if d.diff_type in {"源头输入值变化", "结构/文本变化", "公式口径变化"}]
    source_diff_rows = [
        {
            "位置": f"{d.sheet}!{d.address}",
            "类型": d.diff_type,
            "说明": d.label,
            "旧表": d.old_value,
            "6.30表": d.new_value,
            "差异": d.delta,
        }
        for d in source_diffs
    ]
    total_old = old_table["公司整体"]["净利润"]
    total_new = new_table["公司整体"]["净利润"]
    html_text = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>体培累计净利润表差异分析 2026-06-30</title>
<style>
:root {{
  color-scheme: light;
  --ink: #17202a;
  --muted: #5b6773;
  --line: #d8dee6;
  --bg: #f6f7f9;
  --panel: #ffffff;
  --blue: #1f4e79;
  --green: #1d7f45;
  --red: #b42318;
  --amber: #a15c07;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--ink); font: 14px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
header {{ background: #102a43; color: #fff; padding: 28px 40px 24px; }}
header h1 {{ margin: 0 0 8px; font-size: 28px; letter-spacing: 0; }}
header p {{ margin: 0; color: #dbe7f3; }}
main {{ max-width: 1180px; margin: 0 auto; padding: 24px 24px 48px; }}
section {{ background: var(--panel); border: 1px solid var(--line); border-radius: 8px; margin: 0 0 18px; padding: 20px; }}
h2 {{ margin: 0 0 14px; font-size: 19px; }}
h3 {{ margin: 18px 0 10px; font-size: 15px; color: var(--blue); }}
.grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 14px 0 0; }}
.kpi {{ border: 1px solid var(--line); border-radius: 8px; padding: 14px; background: #fbfcfd; }}
.kpi .label {{ color: var(--muted); font-size: 12px; }}
.kpi .value {{ margin-top: 6px; font-size: 23px; font-weight: 700; }}
.kpi .sub {{ margin-top: 3px; color: var(--muted); font-size: 12px; }}
.callout {{ border-left: 4px solid var(--amber); background: #fff7ed; padding: 12px 14px; margin: 12px 0; }}
.ok {{ border-left-color: var(--green); background: #eefbf2; }}
.risk {{ border-left-color: var(--red); background: #fff1f0; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
th, td {{ border: 1px solid var(--line); padding: 7px 8px; vertical-align: top; }}
th {{ background: #eef3f8; text-align: left; color: #1d3550; }}
td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.pos {{ color: var(--green); font-weight: 650; }}
.neg {{ color: var(--red); font-weight: 650; }}
.muted {{ color: var(--muted); }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
code {{ background: #eef1f4; padding: 1px 4px; border-radius: 4px; }}
@media (max-width: 860px) {{ .grid, .two {{ grid-template-columns: 1fr; }} main {{ padding: 16px; }} header {{ padding: 22px 18px; }} }}
</style>
</head>
<body>
<header>
  <h1>体培累计净利润表差异分析</h1>
  <p>旧表：体培累计净利润.xlsx ｜ 最新表：体培累计净利润6.30.xlsx ｜ 单位：万元</p>
</header>
<main>
<section>
  <h2>结论</h2>
  <div class="callout ok">两份工作簿的 sheet、行列规模和主体公式结构一致；差异只发生在 <code>2026</code> sheet。<code>汇总</code>、<code>2023</code>、<code>2024</code>、<code>2025</code> 均无数值或公式变化。</div>
  <div class="callout risk"><code>汇总</code> 表仍然只汇总 2023-2025，标题也是“开业-2025.7”，没有纳入 2026。若 6.30 文件要作为“累计到 2026-06-30”的利润表，汇总页目前是滞后的。</div>
  <div class="grid">
    <div class="kpi"><div class="label">2026 净利润旧表</div><div class="value">{fmt_num(total_old)}</div><div class="sub">公司整体</div></div>
    <div class="kpi"><div class="label">2026 净利润 6.30 表</div><div class="value">{fmt_num(total_new)}</div><div class="sub">公司整体</div></div>
    <div class="kpi"><div class="label">净利润差异</div><div class="value {'pos' if total_new - total_old > 0 else 'neg'}">{fmt_delta(total_new - total_old)}</div><div class="sub">亏损减少 148.53 万</div></div>
    <div class="kpi"><div class="label">净利润率</div><div class="value">{pct(new_table["公司整体"]["净利润率"])}</div><div class="sub">旧表 {pct(old_table["公司整体"]["净利润率"])}</div></div>
  </div>
</section>

<section>
  <h2>公司整体差异</h2>
  {html_table(summary, {"旧表", "6.30表", "差异"})}
  <h3>净利润差异来源拆解</h3>
  {html_table(contributions, {"对净利润影响"})}
  <div class="callout">主要来源是经营成本从 704.18 万降到 526.16 万，单项让净利润改善 178.02 万；收入下降 36.25 万抵消了一部分改善。</div>
</section>

<section>
  <h2>校区净利润变化</h2>
  {html_table(campus_rows, {"旧表净利润", "6.30表净利润", "差异"})}
  <div class="callout risk">J 列从“十七小”改成“中海”，不是同一校区的简单差异；应视为校区口径替换或数据重分配。</div>
</section>

<section>
  <h2>源头输入变化</h2>
  <p class="muted">源头输入按 2026 sheet 的消课收入、经营成本、平台成本分摊、租金成本四行统计。运营毛利、税金、净利润、净利润率为公式传导结果。</p>
  {html_table(raw_rows, {"旧表", "6.30表", "差异"})}
</section>

<section>
  <h2>文件内来源判断</h2>
  <div class="two">
    <div>
      <h3>可确认</h3>
      <ul>
        <li>最新文件最后修改人为“阿寶”，修改时间为 2026-06-29 09:43:38；旧文件最后修改人为 a296003349@outlook.com，修改时间为 2026-01-04 02:00:09。</li>
        <li>两份文件均无外部链接、无定义名称、无批注、无表格连接；差异来自工作簿内部单元格。</li>
        <li>公式文本只有一处实质变化：<code>2026!J9</code> 从十七小摊销基数 <code>197260.3</code> 改为中海摊销基数 <code>40000</code>。</li>
      </ul>
    </div>
    <div>
      <h3>需复核</h3>
      <ul>
        <li>6.30 表中 <code>极速游隼</code> 的经营成本和平台成本为 0，但仍有 42.03 万消课收入，建议确认是否漏录成本。</li>
        <li><code>二中</code> 从旧表全 0 改为有收入、有成本、有租金，属于新增填数而不是公式变化。</li>
        <li><code>汇总</code> 页未纳入 2026，若对外使用累计净利润，需要改汇总公式或新增 2026 累计汇总页。</li>
      </ul>
    </div>
  </div>
</section>

<section>
  <h2>差异单元格摘要</h2>
  <p class="muted">共发现 {len(diffs)} 个显示值/公式差异；按类型统计：{html.escape(str(diff_counts))}</p>
  {html_table(source_diff_rows, {"差异"})}
</section>
</main>
</body>
</html>
"""
    path.write_text(html_text, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    diffs = collect_diffs()
    old_table = read_2026_table(OLD_PATH)
    new_table = read_2026_table(NEW_PATH)
    summary = company_summary(old_table, new_table)
    campus_rows = campus_net_profit(old_table, new_table)
    raw_rows = raw_input_changes(old_table, new_table)
    contributions = contribution_rows(summary)

    diff_rows = [
        {
            "sheet": d.sheet,
            "address": d.address,
            "label": d.label,
            "type": d.diff_type,
            "old_value": d.old_value,
            "new_value": d.new_value,
            "delta": d.delta,
            "old_formula": d.old_formula,
            "new_formula": d.new_formula,
        }
        for d in diffs
    ]

    write_csv(OUT_DIR / "2026_源头输入差异.csv", raw_rows)
    write_csv(OUT_DIR / "全部单元格差异.csv", diff_rows)
    write_xlsx(
        OUT_DIR / "体培累计净利润_差异明细_20260630.xlsx",
        {
            "公司整体": summary,
            "净利润来源拆解": contributions,
            "校区净利润": campus_rows,
            "源头输入差异": raw_rows,
            "全部单元格差异": diff_rows,
        },
    )
    write_html(OUT_DIR / "体培累计净利润_差异分析_20260630.html", summary, contributions, campus_rows, raw_rows, diffs)

    print(OUT_DIR)
    print(f"diffs={len(diffs)}")
    print(f"net_profit_delta={new_table['公司整体']['净利润'] - old_table['公司整体']['净利润']:.6f}")


if __name__ == "__main__":
    main()

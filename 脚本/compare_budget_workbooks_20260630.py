from __future__ import annotations

import csv
import html
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


OLD_PATH = Path("/Users/sardguo/Downloads/体育26年预算表.xlsx")
NEW_PATH = Path("/Users/sardguo/Downloads/体育26年预算表 - 6.30.xlsx")
OUT_DIR = Path("/Users/sardguo/Desktop/AI工作台/暂存/体育26年预算表差异分析_20260630")

SUMMARY_SPECS = {
    "发生口径": (3, 31),
    "支付口径-": (3, 32),
    "支付口径": (3, 27),
}

CAMPUS_PAIRS = [
    ("一中", "一中校区", "一中校区"),
    ("二中", "二中校区", "二中校区"),
    ("阅海", "阅海校区", "阅海校区"),
    ("极速游隼", "极速游隼校区", "极速游隼校区"),
    ("观湖1馆", "观湖校区1馆", "观湖校区1馆"),
    ("观湖2馆", "观湖校区2馆 ", "观湖校区2馆 "),
    ("湖畔", "湖畔校区", "湖畔校区"),
    ("十七小/中海", "十七小校区", "中海校区"),
    ("十二小", "十二小校区 ", "十二小校区 "),
    ("万达", "吴忠万达", "吴忠万达"),
]

CAMPUS_METRICS = [
    "招生收入",
    "消课收入",
    "管理费用",
    "职工薪酬",
    "主营业务成本",
    "场地租金",
    "合计",
    "月度可用现金流",
]


def num(value: Any) -> float:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else 0.0


def money(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        return f"{value / 10000:,.2f}"
    return str(value)


def delta(value: float) -> str:
    sign = "+" if value > 0 else ""
    return f"{sign}{value / 10000:,.2f}"


def row_map(ws) -> dict[str, int]:
    return {
        str(ws.cell(r, 1).value).strip(): r
        for r in range(1, ws.max_row + 1)
        if ws.cell(r, 1).value is not None
    }


def summary_rows() -> list[dict[str, Any]]:
    old_wb = load_workbook(OLD_PATH, data_only=True, read_only=True)
    new_wb = load_workbook(NEW_PATH, data_only=True, read_only=True)
    rows: list[dict[str, Any]] = []
    for sheet, (start, end) in SUMMARY_SPECS.items():
        old_ws = old_wb[sheet]
        new_ws = new_wb[sheet]
        for r in range(start, end + 1):
            label = new_ws.cell(r, 1).value or old_ws.cell(r, 1).value
            if label is None:
                continue
            old_value = num(old_ws.cell(r, 12).value)
            new_value = num(new_ws.cell(r, 12).value)
            if abs(new_value - old_value) > 1e-6:
                rows.append(
                    {
                        "口径": sheet,
                        "指标": str(label).strip(),
                        "旧表": old_value,
                        "6.30表": new_value,
                        "差异": new_value - old_value,
                    }
                )
    return rows


def campus_rows() -> list[dict[str, Any]]:
    old_wb = load_workbook(OLD_PATH, data_only=True, read_only=True)
    new_wb = load_workbook(NEW_PATH, data_only=True, read_only=True)
    rows: list[dict[str, Any]] = []
    for campus, old_sheet, new_sheet in CAMPUS_PAIRS:
        old_ws = old_wb[old_sheet]
        new_ws = new_wb[new_sheet]
        old_map = row_map(old_ws)
        new_map = row_map(new_ws)
        for metric in CAMPUS_METRICS:
            old_value = num(old_ws.cell(old_map.get(metric, 0), 14).value) if metric in old_map else 0.0
            new_value = num(new_ws.cell(new_map.get(metric, 0), 14).value) if metric in new_map else 0.0
            if abs(new_value - old_value) > 1e-6:
                rows.append(
                    {
                        "校区": campus,
                        "指标": metric,
                        "旧表": old_value,
                        "6.30表": new_value,
                        "差异": new_value - old_value,
                        "备注": "旧表十七小，新表中海，不能简单视为同一校区同比" if campus == "十七小/中海" else "",
                    }
                )
    return rows


def workbook_structure_rows() -> list[dict[str, Any]]:
    old_f = load_workbook(OLD_PATH, data_only=False, read_only=False)
    new_f = load_workbook(NEW_PATH, data_only=False, read_only=False)
    rows: list[dict[str, Any]] = []
    all_sheets = list(dict.fromkeys(old_f.sheetnames + new_f.sheetnames))
    for sheet in all_sheets:
        if sheet not in old_f.sheetnames:
            rows.append({"sheet": sheet, "旧表": "不存在", "6.30表": "新增", "说明": "新增 sheet"})
            continue
        if sheet not in new_f.sheetnames:
            rows.append({"sheet": sheet, "旧表": "存在", "6.30表": "不存在", "说明": "删除/替换 sheet"})
            continue
        ow = old_f[sheet]
        nw = new_f[sheet]
        rows.append(
            {
                "sheet": sheet,
                "旧表": f"{ow.max_row}x{ow.max_column}, formulas={sum(1 for row in ow.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith('='))}, hidden={ow.sheet_state}",
                "6.30表": f"{nw.max_row}x{nw.max_column}, formulas={sum(1 for row in nw.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith('='))}, hidden={nw.sheet_state}",
                "说明": "结构变化" if (ow.max_row, ow.max_column, ow.sheet_state) != (nw.max_row, nw.max_column, nw.sheet_state) else "",
            }
        )
    return rows


def diff_counts() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for mode, label in [(False, "公式/文本"), (True, "显示值")]:
        old_wb = load_workbook(OLD_PATH, data_only=mode, read_only=True)
        new_wb = load_workbook(NEW_PATH, data_only=mode, read_only=True)
        for sheet in [s for s in old_wb.sheetnames if s in new_wb.sheetnames]:
            ow = old_wb[sheet]
            nw = new_wb[sheet]
            count = 0
            examples = []
            for r in range(1, max(ow.max_row, nw.max_row) + 1):
                for c in range(1, max(ow.max_column, nw.max_column) + 1):
                    ov = ow.cell(r, c).value
                    nv = nw.cell(r, c).value
                    if ov != nv:
                        count += 1
                        if len(examples) < 5:
                            examples.append(f"{get_column_letter(c)}{r}: {ov!r} -> {nv!r}")
            if count:
                rows.append({"类型": label, "sheet": sheet, "差异单元格数": count, "示例": "；".join(examples)})
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_xlsx(path: Path, sheets: dict[str, list[dict[str, Any]]]) -> None:
    wb = Workbook()
    wb.remove(wb.active)
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(color="FFFFFF", bold=True)
    for name, rows in sheets.items():
        ws = wb.create_sheet(name[:31])
        if not rows:
            continue
        headers = list(rows[0].keys())
        ws.append(headers)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        for row in rows:
            ws.append([row.get(h) for h in headers])
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(max(len(str(c.value or "")) for c in col) + 2, 48)
    wb.save(path)


def html_table(rows: list[dict[str, Any]], money_cols: set[str] | None = None, max_rows: int | None = None) -> str:
    money_cols = money_cols or set()
    rows = rows[:max_rows] if max_rows else rows
    if not rows:
        return "<p>无差异。</p>"
    headers = list(rows[0].keys())
    out = ["<table><thead><tr>"]
    out += [f"<th>{html.escape(h)}</th>" for h in headers]
    out.append("</tr></thead><tbody>")
    for row in rows:
        out.append("<tr>")
        for h in headers:
            value = row.get(h)
            cls = ""
            if h in money_cols and isinstance(value, (int, float)):
                text = delta(value) if h == "差异" else money(value)
                cls = "num " + ("pos" if value > 0 else "neg" if value < 0 else "")
            else:
                text = "" if value is None else str(value)
            out.append(f'<td class="{cls}">{html.escape(text)}</td>')
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def build_html(summary: list[dict[str, Any]], campus: list[dict[str, Any]], structure: list[dict[str, Any]], counts: list[dict[str, Any]]) -> str:
    def metric(sheet: str, name: str) -> tuple[float, float, float]:
        for row in summary:
            if row["口径"] == sheet and row["指标"] == name:
                return row["旧表"], row["6.30表"], row["差异"]
        return 0.0, 0.0, 0.0

    occ_total = metric("发生口径", "合计")
    pay_total = metric("支付口径-", "合计")
    pay_hidden_total = metric("支付口径", "合计")
    occ_platform = metric("发生口径", "平台提佣")
    pay_platform = metric("支付口径-", "平台提佣")
    recruit = [r for r in campus if r["指标"] == "招生收入"]
    consume = [r for r in campus if r["指标"] == "消课收入"]
    cash = [r for r in campus if r["指标"] == "月度可用现金流"]
    campus_total = [r for r in campus if r["指标"] == "合计"]
    top_summary = sorted(summary, key=lambda r: abs(r["差异"]), reverse=True)[:24]
    top_campus = sorted(campus_total, key=lambda r: abs(r["差异"]), reverse=True)
    top_cash = sorted(cash, key=lambda r: abs(r["差异"]), reverse=True)

    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>体育26年预算表差异分析 2026-06-30</title>
<style>
body{{margin:0;background:#f6f7f9;color:#17202a;font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
header{{background:#102a43;color:white;padding:26px 38px}} h1{{margin:0 0 6px;font-size:27px}} header p{{margin:0;color:#dbe7f3}}
main{{max-width:1180px;margin:0 auto;padding:22px}} section{{background:white;border:1px solid #d8dee6;border-radius:8px;padding:18px;margin-bottom:16px}}
h2{{margin:0 0 12px;font-size:19px}} .grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}}
.kpi{{border:1px solid #d8dee6;border-radius:8px;padding:13px;background:#fbfcfd}} .label{{color:#5b6773;font-size:12px}} .value{{font-size:22px;font-weight:700;margin-top:5px}}
.callout{{border-left:4px solid #a15c07;background:#fff7ed;padding:11px 13px;margin:12px 0}} .risk{{border-left-color:#b42318;background:#fff1f0}}
table{{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px}} th,td{{border:1px solid #d8dee6;padding:7px 8px;vertical-align:top}} th{{background:#eef3f8;text-align:left}}
.num{{text-align:right;font-variant-numeric:tabular-nums}} .pos{{color:#1d7f45;font-weight:650}} .neg{{color:#b42318;font-weight:650}} code{{background:#eef1f4;padding:1px 4px;border-radius:4px}}
@media(max-width:860px){{.grid{{grid-template-columns:1fr}}header{{padding:20px}}main{{padding:14px}}}}
</style></head><body>
<header><h1>体育26年预算表差异分析</h1><p>旧表：体育26年预算表.xlsx ｜ 最新表：体育26年预算表 - 6.30.xlsx ｜ 金额单位：万元</p></header>
<main>
<section><h2>结论</h2>
<div class="callout">6.30 预算表不是简单填几项数，而是重构了校区明细：多数校区删掉“系数”行，改为直接填 1-12 月招生/消课/费用；旧 <code>十七小校区</code> 被 <code>中海校区</code> 替换；<code>观湖校区2馆</code> 在新表隐藏且基本清零。</div>
<div class="callout risk">一级复核点：6.30 的 <code>发生口径</code> 中“平台提佣”为 {money(occ_platform[1])} 万，但 <code>支付口径-</code> 同项为 {money(pay_platform[1])} 万。两张汇总口径相差 {money(occ_platform[1]-pay_platform[1])} 万，像是发生口径第 18 行硬填/公式口径错位。</div>
<div class="grid">
<div class="kpi"><div class="label">发生口径合计</div><div class="value">{money(occ_total[1])}</div><div class="label">旧表 {money(occ_total[0])}，差异 {delta(occ_total[2])}</div></div>
<div class="kpi"><div class="label">支付口径-合计</div><div class="value">{money(pay_total[1])}</div><div class="label">旧表 {money(pay_total[0])}，差异 {delta(pay_total[2])}</div></div>
<div class="kpi"><div class="label">隐藏支付口径合计</div><div class="value">{money(pay_hidden_total[1])}</div><div class="label">旧表 {money(pay_hidden_total[0])}，差异 {delta(pay_hidden_total[2])}</div></div>
<div class="kpi"><div class="label">校区明细支出合计</div><div class="value">813.54</div><div class="label">旧表 816.71，差异 -3.17</div></div>
</div></section>
<section><h2>汇总口径主要差异</h2>{html_table(top_summary, {"旧表","6.30表","差异"})}</section>
<section><h2>校区支出合计变化</h2>{html_table(top_campus, {"旧表","6.30表","差异"})}</section>
<section><h2>招生收入变化</h2>{html_table(sorted(recruit, key=lambda r: abs(r["差异"]), reverse=True), {"旧表","6.30表","差异"})}</section>
<section><h2>消课收入变化</h2>{html_table(sorted(consume, key=lambda r: abs(r["差异"]), reverse=True), {"旧表","6.30表","差异"})}
<div class="callout risk">6.30 预算表中“极速游隼”的 42.03 万在招生收入，不在消课收入；而净利润表 6.30 把极速游隼 42.03 万放在消课收入。这是预算表与利润表的关键口径不一致。</div></section>
<section><h2>月度可用现金流变化</h2>{html_table(top_cash, {"旧表","6.30表","差异"})}</section>
<section><h2>结构变化</h2>{html_table(structure)}</section>
<section><h2>单元格差异统计</h2>{html_table(counts, max_rows=30)}</section>
</main></body></html>"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = summary_rows()
    campus = campus_rows()
    structure = workbook_structure_rows()
    counts = diff_counts()
    write_csv(OUT_DIR / "汇总口径差异.csv", summary)
    write_csv(OUT_DIR / "校区年度指标差异.csv", campus)
    write_csv(OUT_DIR / "结构变化.csv", structure)
    write_xlsx(OUT_DIR / "体育26年预算表_差异明细_20260630.xlsx", {
        "汇总口径差异": summary,
        "校区年度指标差异": campus,
        "结构变化": structure,
        "单元格差异统计": counts,
    })
    (OUT_DIR / "体育26年预算表_差异分析_20260630.html").write_text(
        build_html(summary, campus, structure, counts),
        encoding="utf-8",
    )
    print(OUT_DIR)
    print(f"summary_rows={len(summary)} campus_rows={len(campus)}")


if __name__ == "__main__":
    main()

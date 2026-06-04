from pathlib import Path
from datetime import datetime
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter


SOURCE_FILES = [
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_中海校区20260525.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_一中校区20260525.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_20260525湖畔.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_吴忠校区202605251.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_阅海校区20260525.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_20260525.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_20260525 二中.xlsx"),
    Path("/Users/sardguo/Downloads/鲸锐体育_OB资料采集_05校区经营档案_20260525 实验二小.xlsx"),
]

OUT_DIR = Path("/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525/整理结果/05校区经营档案")
OB_DIR = Path("/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/校区经营档案")
SUMMARY_XLSX = OUT_DIR / "鲸锐体育_校区经营档案汇总_20260525.xlsx"

FIELDS = ["校区", "负责人", "团队结构", "核心课程/班型", "主力客群", "当前经营目标", "主要增长动作", "当前风险/问题", "家长/市场特点", "竞品/周边情况", "需要总部支持", "更新时间", "填写人", "敏感等级", "备注"]

CANON = {
    "一中": "一中校区",
    "一中校区": "一中校区",
    "二中": "二中校区",
    "二中校区": "二中校区",
    "吴忠": "吴忠校区",
    "吴忠校区": "吴忠校区",
    "吴忠万达": "吴忠校区",
    "阅海": "阅海校区",
    "阅海校区": "阅海校区",
    "实验二小": "实验二小校区",
    "实验二小校区": "实验二小校区",
    "湖畔": "湖畔校区",
    "湖畔校区": "湖畔校区",
    "十二小": "十二小校区",
    "十二小校区": "十二小校区",
    "中海": "中海环宇校区",
    "中海环宇": "中海环宇校区",
    "中海环宇校区": "中海环宇校区",
}

EXPECTED_BY_FILE = {
    "中海": "中海环宇校区",
    "一中": "一中校区",
    "湖畔": "湖畔校区",
    "吴忠": "吴忠校区",
    "阅海": "阅海校区",
    "二中": "二中校区",
    "实验二小": "实验二小校区",
}

ORDER = ["一中校区", "二中校区", "阅海校区", "实验二小校区", "湖畔校区", "十二小校区", "吴忠校区", "中海环宇校区"]


def clean(v):
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d")
    return str(v).strip()


def canonical_campus(name):
    value = clean(name)
    return CANON.get(value, value)


def expected_for_file(path):
    stem = path.stem
    for key, campus in EXPECTED_BY_FILE.items():
        if key in stem:
            return campus
    # Plain "20260525.xlsx" is the 十二小 returned file.
    return "十二小校区"


def read_rows():
    rows = []
    ignored = []
    for path in SOURCE_FILES:
        expected = expected_for_file(path)
        wb = load_workbook(path, data_only=True)
        ws = wb["05校区经营档案"]
        headers = [clean(ws.cell(3, c).value) for c in range(1, ws.max_column + 1)]
        for r in range(4, ws.max_row + 1):
            values = [clean(ws.cell(r, c).value) for c in range(1, ws.max_column + 1)]
            if not any(values):
                continue
            item = dict(zip(headers, values))
            item["校区"] = canonical_campus(item.get("校区"))
            if item["校区"].startswith("填写提醒："):
                continue
            item["来源文件"] = str(path)
            if item["校区"] == expected:
                rows.append(item)
            else:
                ignored.append({"来源文件": str(path), "行号": r, "校区": item["校区"], "原因": f"与文件预期校区 {expected} 不一致，判断为模板示例行"})
    latest = {}
    for row in rows:
        latest[row["校区"]] = row
    return [latest[c] for c in ORDER if c in latest], ignored


def md_escape(text):
    return clean(text).replace("\n", "<br>")


def write_summary_xlsx(rows, ignored):
    wb = Workbook()
    ws = wb.active
    ws.title = "校区经营档案汇总"
    headers = FIELDS + ["来源文件"]
    ws.append(headers)
    for row in rows:
        ws.append([row.get(h, "") for h in headers])

    dark = "1E2A3B"
    thin = Side(style="thin", color="D9DEE7")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=dark)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    for i, h in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(i)].width = 18 if len(h) < 8 else 28
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    issue = wb.create_sheet("忽略的模板示例行")
    issue.append(["来源文件", "行号", "校区", "原因"])
    for item in ignored:
        issue.append([item["来源文件"], item["行号"], item["校区"], item["原因"]])
    for cell in issue[1]:
        cell.font = Font(bold=True)

    wb.save(SUMMARY_XLSX)


def profile_note(row):
    campus = row["校区"]
    source = row["来源文件"]
    return f"""# {campus}经营档案

更新时间：{row.get("更新时间") or "2026-05-25"}

确认状态：校区已填写，待老板复核

来源文件：`{source}`

## 基础信息

| 项目 | 内容 |
|---|---|
| 校区 | {md_escape(campus)} |
| 负责人 | {md_escape(row.get("负责人"))} |
| 团队结构 | {md_escape(row.get("团队结构"))} |
| 核心课程 / 班型 | {md_escape(row.get("核心课程/班型"))} |
| 主力客群 | {md_escape(row.get("主力客群"))} |
| 当前经营目标 | {md_escape(row.get("当前经营目标"))} |
| 填写人 | {md_escape(row.get("填写人"))} |
| 敏感等级 | {md_escape(row.get("敏感等级"))} |

## 增长动作

{md_escape(row.get("主要增长动作")) or "待补充"}

## 当前风险 / 问题

{md_escape(row.get("当前风险/问题")) or "待补充"}

## 家长 / 市场特点

{md_escape(row.get("家长/市场特点")) or "待补充"}

## 竞品 / 周边情况

{md_escape(row.get("竞品/周边情况")) or "待补充"}

## 需要总部支持

{md_escape(row.get("需要总部支持")) or "待补充"}

## 备注

{md_escape(row.get("备注")) or "无"}

## 后续处理

- 用于校区经营档案和后续 OB 问答。
- 涉及目标、资源支持、风险处理时，需要老板复核后再作为执行口径。
"""


def write_ob_notes(rows, ignored):
    OB_DIR.mkdir(parents=True, exist_ok=True)
    for row in rows:
        (OB_DIR / f"{row['校区']}经营档案.md").write_text(profile_note(row), encoding="utf-8")

    summary_rows = "\n".join(
        f"| [[鲸锐体育/校区经营档案/{row['校区']}经营档案|{row['校区']}]] | {md_escape(row.get('负责人'))} | {md_escape(row.get('团队结构'))} | {md_escape(row.get('当前经营目标'))} | {md_escape(row.get('主要增长动作'))} | {md_escape(row.get('当前风险/问题'))} | {md_escape(row.get('需要总部支持'))} |"
        for row in rows
    )
    ignored_rows = "\n".join(
        f"| `{Path(item['来源文件']).name}` | {item['行号']} | {item['校区']} | {item['原因']} |"
        for item in ignored
    ) or "| 无 |  |  |  |"
    index = f"""# 校区经营档案索引

更新时间：2026-05-25

确认状态：校区已填写，待老板复核

整理范围：8 份校区经营档案回收表。

汇总 Excel：`{SUMMARY_XLSX}`

## 校区总览

| 校区 | 负责人 | 团队结构 | 当前经营目标 | 主要增长动作 | 当前风险 / 问题 | 需要总部支持 |
|---|---|---|---|---|---|---|
{summary_rows}

## 已生成档案

{chr(10).join(f'- [[鲸锐体育/校区经营档案/{row["校区"]}经营档案|{row["校区"]}经营档案]]' for row in rows)}

## 整理说明

- 部分回收表中保留了模板示例“十二小”行，已按文件名和校区匹配规则忽略。
- 本批资料敏感等级均按“内部”处理。
- 经营目标、总部支持、风险问题建议由老板复核后再升级为执行口径。

## 忽略的模板示例行

| 来源文件 | 行号 | 校区 | 原因 |
|---|---:|---|---|
{ignored_rows}
"""
    (OB_DIR / "校区经营档案索引.md").write_text(index, encoding="utf-8")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows, ignored = read_rows()
    write_summary_xlsx(rows, ignored)
    write_ob_notes(rows, ignored)
    print(f"rows={len(rows)} ignored={len(ignored)}")
    print(SUMMARY_XLSX)
    print(OB_DIR / "校区经营档案索引.md")


if __name__ == "__main__":
    main()

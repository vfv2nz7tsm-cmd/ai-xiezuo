from __future__ import annotations

import html
import os
import re
import zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET


BASE_DIR = Path("/Volumes/Lexar2T/AI协作/暂存/考勤系统上线准备")
XLSX_PATH = BASE_DIR / "鲸锐体育考勤系统基础数据填写模板_2026-06上线.xlsx"
HTML_PATH = BASE_DIR / "鲸锐体育考勤系统基础数据填写说明_2026-06上线.html"


def col_name(index: int) -> str:
    name = ""
    while index:
        index, rem = divmod(index - 1, 26)
        name = chr(65 + rem) + name
    return name


def cell_ref(row: int, col: int) -> str:
    return f"{col_name(col)}{row}"


def xml_escape(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def sheet_xml(rows: list[list[object]], widths: list[int] | None = None, freeze_row: int = 1) -> str:
    max_cols = max((len(r) for r in rows), default=1)
    widths = widths or [16] * max_cols
    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">',
        '<sheetViews><sheetView workbookViewId="0">',
    ]
    if freeze_row:
        parts.append(
            f'<pane ySplit="{freeze_row}" topLeftCell="A{freeze_row + 1}" activePane="bottomLeft" state="frozen"/>'
        )
    parts.append("</sheetView></sheetViews>")
    parts.append("<cols>")
    for idx in range(1, max_cols + 1):
        width = widths[idx - 1] if idx <= len(widths) else 16
        parts.append(f'<col min="{idx}" max="{idx}" width="{width}" customWidth="1"/>')
    parts.append("</cols><sheetData>")
    for r_idx, row in enumerate(rows, start=1):
        style = 1 if r_idx == 1 else 0
        height = ' ht="24" customHeight="1"' if r_idx == 1 else ""
        parts.append(f'<row r="{r_idx}"{height}>')
        for c_idx in range(1, max_cols + 1):
            value = row[c_idx - 1] if c_idx <= len(row) else ""
            ref = cell_ref(r_idx, c_idx)
            if value == "":
                parts.append(f'<c r="{ref}" s="{style}"/>')
            elif isinstance(value, (int, float)) and not isinstance(value, bool):
                parts.append(f'<c r="{ref}" s="{style}"><v>{value}</v></c>')
            else:
                parts.append(
                    f'<c r="{ref}" s="{style}" t="inlineStr"><is><t>{xml_escape(value)}</t></is></c>'
                )
        parts.append("</row>")
    parts.append("</sheetData>")
    parts.append(
        f'<autoFilter ref="A1:{col_name(max_cols)}{max(1, len(rows))}"/>'
        f'<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/>'
        "</worksheet>"
    )
    return "".join(parts)


def safe_sheet_file(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]+", "_", name)


def write_xlsx(sheets: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
    ]
    for idx in range(1, len(sheets) + 1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{idx}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    content_types.append("</Types>")

    workbook_sheets = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>']
    workbook_sheets.append('<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">')
    workbook_sheets.append("<sheets>")
    for idx, sheet in enumerate(sheets, start=1):
        workbook_sheets.append(
            f'<sheet name="{xml_escape(sheet["name"])}" sheetId="{idx}" r:id="rId{idx}"/>'
        )
    workbook_sheets.append("</sheets></workbook>")

    rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>',
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>',
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>',
        "</Relationships>",
    ]
    workbook_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for idx in range(1, len(sheets) + 1):
        workbook_rels.append(
            f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        )
    workbook_rels.append(
        f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    )
    workbook_rels.append("</Relationships>")

    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2"><font><sz val="11"/><name val="Arial"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Arial"/></font></fonts>
<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1F4E79"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/></cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""

    today = date.today().isoformat()
    core = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>鲸锐体育考勤系统基础数据填写模板</dc:title><dc:creator>Codex</dc:creator><cp:lastModifiedBy>Codex</cp:lastModifiedBy><dcterms:created xsi:type="dcterms:W3CDTF">{today}T00:00:00Z</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">{today}T00:00:00Z</dcterms:modified>
</cp:coreProperties>"""
    app = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Codex</Application></Properties>"""

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "".join(content_types))
        zf.writestr("_rels/.rels", "".join(rels))
        zf.writestr("xl/workbook.xml", "".join(workbook_sheets))
        zf.writestr("xl/_rels/workbook.xml.rels", "".join(workbook_rels))
        zf.writestr("xl/styles.xml", styles)
        zf.writestr("docProps/core.xml", core)
        zf.writestr("docProps/app.xml", app)
        for idx, sheet in enumerate(sheets, start=1):
            zf.writestr(
                f"xl/worksheets/sheet{idx}.xml",
                sheet_xml(sheet["rows"], sheet.get("widths"), sheet.get("freeze_row", 1)),
            )


def build_sheets() -> list[dict[str, object]]:
    sheets = []
    sheets.append({
        "name": "0_填写说明",
        "widths": [22, 80],
        "rows": [
            ["项目", "说明"],
            ["用途", "用于 2026 年 6 月上线考勤模块前，由人事经理补齐基础数据。后续可导入日报服务器的人事/考勤系统。"],
            ["填写原则", "先填员工主档，再填校区审批关系、班次排班、请假类型、扣款规则。黄色/备注类字段后续由系统配置人员复核。"],
            ["敏感信息", "身份证号、手机号、薪资等真实敏感字段请在正式版本中按需填写；发送给 AI 或同步 Obsidian 时只保留脱敏摘要。"],
            ["上线目标", "员工每日提交出勤状态；请假申请由校长审批；系统记录审批结果；自动生成月度考勤报表、缺勤预警和薪酬导出。"],
            ["建议截止", "请 HR 在 2026-06-05 前补齐员工主档和审批关系；2026-06-10 前确认班次、扣款和请假规则；6 月中旬可试运行。"],
        ],
    })

    sheets.append({
        "name": "1_员工主档",
        "widths": [14, 12, 12, 16, 16, 14, 14, 14, 14, 14, 14, 18, 18, 14, 20, 20, 20, 30],
        "rows": [
            ["employee_code", "姓名", "在职状态", "所属校区", "所属部门", "岗位", "员工类型", "入职日期", "离职日期", "直接上级", "审批校长", "手机号", "身份证号", "计薪方式", "薪酬表匹配字段", "是否参与考勤", "默认班次", "备注"],
            ["JR-0001", "示例-张三", "在职", "阅海", "教学部", "教练", "全职", "2026-03-01", "", "示例-李校长", "示例-李校长", "请HR填写", "请HR填写", "月薪", "员工编号/姓名", "是", "晚班", "示例行，可删除"],
            ["JR-0002", "示例-李四", "在职", "中海环宇", "销售部", "课程顾问", "全职", "2026-04-15", "", "示例-王校长", "示例-王校长", "请HR填写", "请HR填写", "月薪+提成", "员工编号/姓名", "是", "早班", ""],
            ["JR-0003", "示例-兼职A", "在职", "一中", "教学部", "兼职教练", "兼职", "2026-05-01", "", "示例-赵校长", "示例-赵校长", "请HR填写", "", "课时/日结", "员工编号/姓名", "按需", "按排班", "兼职是否纳入月度扣款需确认"],
        ],
    })

    sheets.append({
        "name": "2_校区审批关系",
        "widths": [14, 14, 14, 16, 16, 16, 18, 18, 30],
        "rows": [
            ["校区", "校长", "校长员工编号", "备用审批人", "HR复核人", "审批范围", "请假超几天需总经理审批", "是否启用缺勤预警", "备注"],
            ["一中", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["二中", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["吴忠", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["阅海", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["实验二小", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["湖畔", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["十二小", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
            ["中海环宇", "请HR填写", "", "", "请HR填写", "本校区员工", 2, "是", ""],
        ],
    })

    sheets.append({
        "name": "3_班次与排班规则",
        "widths": [14, 14, 14, 14, 14, 18, 18, 18, 28],
        "rows": [
            ["班次编码", "班次名称", "上班时间", "下班时间", "标准工时", "迟到宽限分钟", "严重迟到分钟", "是否默认启用", "适用对象/备注"],
            ["SHIFT-A", "早班", "08:30", "18:00", 9.5, 0, 30, "是", "参考既有考勤分析；午休口径 HR 确认"],
            ["SHIFT-B", "晚班", "10:00", "20:00", 9.5, 0, 30, "是", "参考既有考勤分析；午休口径 HR 确认"],
            ["SHIFT-FLEX", "弹性/按课表", "按排班", "按排班", "", 0, 30, "按需", "兼职、临时代课、赛事日"],
            ["休息规则", "大周", "周一全天", "周二全天", "休2天", "", "", "是", "需按月确认具体周次"],
            ["休息规则", "小周", "周一全天", "周二上午", "休1.5天", "", "", "是", "需按月确认具体周次"],
        ],
    })

    sheets.append({
        "name": "4_请假类型规则",
        "widths": [16, 14, 14, 16, 18, 18, 18, 24, 24],
        "rows": [
            ["leave_type", "中文名称", "单位", "是否扣薪", "是否占应出勤", "是否需附件", "默认审批人", "薪酬影响", "备注"],
            ["personal", "事假", "小时/天", "是", "是", "否", "校长", "按制度扣减", ""],
            ["sick", "病假", "小时/天", "按规则", "是", "建议", "校长", "可能影响病假工资", "病假工资规则需 HR 确认"],
            ["annual", "年假", "天", "否", "是", "否", "校长", "不扣薪", ""],
            ["comp_off", "调休", "小时/天", "否", "是", "否", "校长", "不扣薪", "需有调休余额"],
            ["maternity", "产假", "天", "按制度", "是", "是", "HR/总经理", "按制度", ""],
            ["paternity", "陪产假", "天", "按制度", "是", "是", "HR/总经理", "按制度", ""],
            ["marriage", "婚假", "天", "否", "是", "是", "校长/HR", "不扣薪", ""],
            ["bereavement", "丧假", "天", "否", "是", "按需", "校长/HR", "不扣薪", ""],
            ["menstrual", "例假", "天", "按规则", "是", "否", "校长", "按制度", "原 HR 汇总表已有口径"],
        ],
    })

    sheets.append({
        "name": "5_考勤扣款规则",
        "widths": [18, 20, 16, 16, 20, 34],
        "rows": [
            ["规则项", "触发条件", "扣款金额/算法", "是否自动计算", "是否允许HR裁量", "备注"],
            ["迟到/早退", "≤30分钟", "50元/次", "是", "是", "来自既有3月分析，HR可最终确认"],
            ["迟到/早退", ">30且≤60分钟", "100元/次", "是", "是", "超过60分钟进入旷工判断"],
            ["忘打卡", "每月前3次", "0元", "是", "是", "前3次豁免"],
            ["忘打卡", "超过3次", "(次数-3)*100元", "是", "是", "建议系统先算，HR复核"],
            ["旷工", "60分钟~2小时", "半日旷工", "是", "是", "需结合请假审批"],
            ["旷工", ">2小时或未请假", "一日旷工", "是", "是", "建议高亮预警"],
            ["连续异常", "连续迟到3次或累计5次", "计旷工一日", "系统预警", "是", "上线前确认是否严格执行"],
            ["薪酬导出", "考勤扣款合计", "迟到扣款+漏打卡扣款+病假工资+旷工扣款", "是", "是", "导出给工资表，不直接改薪资源表"],
        ],
    })

    sheets.append({
        "name": "6_月度报表导出口径",
        "widths": [20, 18, 18, 18, 32],
        "rows": [
            ["导出字段", "来源", "系统字段建议", "是否必填", "说明"],
            ["月份", "系统生成", "month", "是", "如 2026-06"],
            ["员工编号", "员工主档", "employee_code", "是", "优先作为薪酬匹配键"],
            ["姓名", "员工主档", "employee_name", "是", "同名员工必须用员工编号区分"],
            ["所属校区", "员工主档", "campus", "是", ""],
            ["应出勤天数", "排班规则", "required_days", "是", "按大小周、入离职日期计算"],
            ["实际出勤天数", "每日提交/审批", "actual_days", "是", "HR最终确认值"],
            ["请假合计", "请假记录", "leave_total", "是", "按类型展开"],
            ["迟到早退次数", "打卡记录", "late_early_count", "是", ""],
            ["忘打卡次数", "打卡记录", "missing_punch_count", "是", ""],
            ["旷工天数", "系统判定+HR确认", "absence_days", "是", ""],
            ["考勤扣款合计", "规则计算", "attendance_deduction", "是", "导入薪酬表"],
            ["HR复核状态", "HR操作", "hr_review_status", "是", "未复核/已复核/已锁定"],
            ["校长审批备注", "审批记录", "principal_note", "否", "用于追溯"],
        ],
    })

    sheets.append({
        "name": "7_上线检查清单",
        "widths": [20, 44, 18, 18, 28],
        "rows": [
            ["模块", "检查项", "负责人", "建议截止", "状态/备注"],
            ["基础数据", "员工主档补齐：在职、离职、校区、岗位、审批校长、是否参与考勤", "HR", "2026-06-05", "待填"],
            ["基础数据", "校区审批关系确认：校长、备用审批人、HR复核人", "HR/总经理", "2026-06-05", "待填"],
            ["规则", "班次、大小周、应出勤计算口径确认", "HR/运营", "2026-06-10", "待填"],
            ["规则", "请假类型、附件要求、审批层级确认", "HR", "2026-06-10", "待填"],
            ["规则", "迟到、漏打卡、旷工、病假工资扣款口径确认", "HR/财务", "2026-06-10", "待填"],
            ["系统", "新增 attendance 表及关联 leave_requests / approvals / attendance_monthly_summary", "技术", "2026-06-15", "待做"],
            ["系统", "员工每日打卡/出勤状态提交页面", "技术", "2026-06-15", "待做"],
            ["系统", "请假申请、校长审批、HR复核页面", "技术", "2026-06-18", "待做"],
            ["报表", "月度考勤报表、缺勤预警、薪酬导出", "技术/HR", "2026-06-20", "待做"],
            ["试运行", "选1-2个校区试跑一周，月底与现有HR汇总表对账", "HR/运营/技术", "2026-06-25", "待做"],
        ],
    })

    sheets.append({
        "name": "8_数据字典",
        "widths": [22, 22, 18, 50],
        "rows": [
            ["字段/枚举", "可选值", "建议数据库字段", "说明"],
            ["在职状态", "在职/试用/兼职/停薪留职/已离职", "employment_status", "用于判断是否生成月度考勤"],
            ["员工类型", "全职/兼职/实习/外包", "employee_type", "决定是否按月度考勤扣款"],
            ["是否参与考勤", "是/否/按需", "attendance_enabled", "兼职和外包可按需"],
            ["出勤状态", "正常/迟到/早退/缺卡/请假/外出/出差/休息/旷工", "attendance_status", "员工每日提交和系统判定都使用"],
            ["审批状态", "待校长审批/校长通过/校长驳回/HR复核/已锁定", "approval_status", "请假与异常考勤审批流"],
            ["HR复核状态", "未复核/已复核/已锁定", "hr_review_status", "月度报表锁定后才导出薪酬"],
            ["校区", "一中/二中/吴忠/阅海/实验二小/湖畔/十二小/中海环宇", "campus", "当前 8 个校区"],
        ],
    })
    return sheets


def write_html(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>鲸锐体育考勤系统基础数据填写说明</title>
<style>
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,"Microsoft YaHei",sans-serif;margin:0;color:#17202a;background:#f7f8fa;line-height:1.65}
main{max-width:980px;margin:0 auto;padding:36px 22px 56px}
h1{font-size:30px;margin:0 0 8px;color:#0f2f4a}
h2{font-size:20px;margin:30px 0 10px;color:#173f5f}
.meta{color:#5d6d7e;margin-bottom:22px}
section{background:#fff;border:1px solid #e6e9ef;border-radius:8px;padding:20px 22px;margin:16px 0}
table{width:100%;border-collapse:collapse;background:#fff}
th,td{border:1px solid #d9dee7;padding:9px 10px;text-align:left;vertical-align:top}
th{background:#173f5f;color:white}
.tag{display:inline-block;background:#eaf3f8;color:#173f5f;border:1px solid #c8dbe8;border-radius:4px;padding:2px 7px;margin-right:6px}
code{background:#eef2f6;padding:2px 5px;border-radius:4px}
</style>
</head>
<body>
<main>
<h1>鲸锐体育考勤系统基础数据填写说明</h1>
<div class="meta">用于 2026 年 6 月上线日报服务器独立考勤模块。本说明配套 Excel 模板交由 HR 补齐。</div>
<section>
<h2>本次要 HR 先补齐什么</h2>
<p><span class="tag">员工主档</span><span class="tag">审批关系</span><span class="tag">班次排班</span><span class="tag">请假规则</span><span class="tag">扣款规则</span><span class="tag">薪酬导出字段</span></p>
<p>这批基础数据会决定后续系统能否自动生成每日出勤、请假审批、月度考勤报表、缺勤预警和工资表扣款导出。</p>
</section>
<section>
<h2>Excel 页签说明</h2>
<table>
<tr><th>页签</th><th>填写重点</th><th>用途</th></tr>
<tr><td>1_员工主档</td><td>员工编号、姓名、校区、岗位、入离职日期、审批校长、是否参与考勤</td><td>决定系统为谁生成考勤记录</td></tr>
<tr><td>2_校区审批关系</td><td>每个校区的校长、备用审批人、HR复核人</td><td>决定请假和异常考勤流向</td></tr>
<tr><td>3_班次与排班规则</td><td>早班、晚班、大小周、兼职/按课表规则</td><td>决定应出勤天数和迟到判定</td></tr>
<tr><td>4_请假类型规则</td><td>事假、病假、年假、调休等是否扣薪、是否需附件</td><td>决定请假审批和月报统计</td></tr>
<tr><td>5_考勤扣款规则</td><td>迟到、漏打卡、旷工、病假工资规则</td><td>决定薪酬导出扣款口径</td></tr>
<tr><td>6_月度报表导出口径</td><td>月报和工资表需要哪些字段</td><td>决定后续导出格式</td></tr>
<tr><td>7_上线检查清单</td><td>6 月上线前责任人、截止日期、状态</td><td>项目推进表</td></tr>
</table>
</section>
<section>
<h2>建议上线节奏</h2>
<p><strong>6月5日前：</strong>补齐员工主档和校区审批关系。</p>
<p><strong>6月10日前：</strong>确认班次、大小周、请假、扣款、薪酬导出口径。</p>
<p><strong>6月中旬：</strong>搭建数据库和页面，在 1-2 个校区试运行。</p>
<p><strong>6月底：</strong>用系统月报与现有 HR 汇总表对账，确认后再进入正式薪酬导出。</p>
</section>
<section>
<h2>后续系统建议表结构</h2>
<p>核心表建议包括：<code>employees</code>、<code>attendance</code>、<code>leave_requests</code>、<code>attendance_approvals</code>、<code>attendance_monthly_summary</code>、<code>attendance_rules</code>。其中用户提出的新建 <code>attendance</code> 表用于每日出勤状态记录，月度报表从每日记录和请假审批汇总生成。</p>
</section>
</main>
</body>
</html>
"""
    path.write_text(content, encoding="utf-8")


def verify_xlsx(path: Path) -> None:
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        required = ["[Content_Types].xml", "xl/workbook.xml", "xl/styles.xml", "xl/worksheets/sheet1.xml"]
        missing = [name for name in required if name not in names]
        if missing:
            raise RuntimeError(f"missing required xlsx parts: {missing}")
        for name in names:
            if name.endswith(".xml"):
                ET.fromstring(zf.read(name))


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    write_xlsx(build_sheets(), XLSX_PATH)
    write_html(HTML_PATH)
    verify_xlsx(XLSX_PATH)
    print(XLSX_PATH)
    print(HTML_PATH)


if __name__ == "__main__":
    main()

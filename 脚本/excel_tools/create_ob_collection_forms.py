from pathlib import Path
from datetime import date
from html import escape

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter


OUT_DIR = Path("/Volumes/Lexar2T/鲸锐体育/文档/资料收集/Obsidian资料采集_20260525")
XLSX_PATH = OUT_DIR / "鲸锐体育_OB知识库资料采集表_8类_20260525.xlsx"
HTML_PATH = OUT_DIR / "鲸锐体育_OB知识库资料采集表_填写说明.html"
SPLIT_DIR = OUT_DIR / "单独表格"

CAMPUSES = ["一中", "二中", "吴忠", "阅海", "实验二小", "湖畔", "十二小", "中海环宇", "体培管理中心", "全公司"]
YES_NO = ["是", "否", "待确认"]
SENSITIVITY = ["公开", "内部", "敏感", "高度敏感"]
STATUS = ["当前执行", "待确认", "历史参考", "拟定中", "已废止"]


SHEETS = [
    {
        "title": "01当前执行政策",
        "purpose": "收集各校区正在执行的招生、续费、转介绍、体验课、退费、活动优惠等政策。",
        "headers": ["校区", "政策类别", "政策名称", "当前是否执行", "适用对象", "生效日期", "截止日期", "核心规则", "价格/优惠/奖励", "审批人", "负责人", "原文件路径或截图名", "敏感等级", "备注"],
        "example": ["一中", "转介绍", "老带新奖励", "是", "老学员家长", "2026-05-01", "长期", "老学员介绍新学员成交后给予奖励", "示例：赠课/现金/抵扣，请写清", "郭仲奇", "王伯阳", "如有文件请写路径", "内部", "不确定处写待确认"],
        "validations": {0: CAMPUSES, 3: YES_NO, 12: SENSITIVITY},
    },
    {
        "title": "02薪酬绩效规则",
        "purpose": "收集岗位薪酬、提成、绩效、考核项。只填规则，不填个人工资明细。",
        "headers": ["适用校区", "岗位", "规则类型", "规则名称", "当前状态", "计算口径", "指标/门槛", "奖励或扣罚", "结算周期", "生效日期", "负责人", "审批人", "原文件路径", "是否涉及个人薪资明细", "敏感等级", "备注"],
        "example": ["全公司", "校区校长", "绩效", "校区营收绩效", "待确认", "按月营收/课消/续费等口径计算", "请写清达标条件", "请写清金额或比例", "月度", "2026-06-01", "石曼", "郭仲奇", "新版文件路径", "否", "敏感", "不要填个人工资"],
        "validations": {0: CAMPUSES, 4: STATUS, 13: YES_NO, 14: SENSITIVITY},
    },
    {
        "title": "03私域名单索引",
        "purpose": "收集私域名单的位置、用途、字段和负责人。默认不填完整学员明细。",
        "headers": ["校区", "名单名称", "名单用途", "名单类型", "更新时间", "负责人", "字段包含哪些", "人数/规模", "原文件路径", "是否允许导入明细", "建议导入方式", "敏感等级", "备注"],
        "example": ["阅海", "沉默学员激活名单", "二次激活/续费跟进", "学员/家长", "2026-05-25", "沈晖", "姓名、手机号、课程、最近到课时间", "约100人", "表格路径", "否", "只导入索引和字段，不导入手机号", "高度敏感", "如允许明细，需老板确认"],
        "validations": {0: CAMPUSES, 9: YES_NO, 11: SENSITIVITY},
    },
    {
        "title": "04日报系统运营手册",
        "purpose": "收集各角色日报填报、查看、纠错、催交、复盘的实际流程。",
        "headers": ["校区/部门", "流程名称", "适用角色", "使用频率", "操作步骤", "负责人", "常见错误", "纠错方式", "需要看的页面/链接", "是否当前执行", "是否需要培训", "原文件路径", "敏感等级", "备注"],
        "example": ["全公司", "每日日报填报", "校长/教练/顾问", "每天", "打开入口-选择身份-填写-确认提交", "黄泳翔", "填错校区/漏填续费", "联系管理员或重新提交", "entry/summary", "是", "是", "无", "内部", "写真实操作"],
        "validations": {0: CAMPUSES, 9: YES_NO, 10: YES_NO, 12: SENSITIVITY},
    },
    {
        "title": "05校区经营档案",
        "purpose": "每个校区一页档案所需信息：负责人、团队、课程、客群、问题、目标、当前动作。",
        "headers": ["校区", "负责人", "团队结构", "核心课程/班型", "主力客群", "当前经营目标", "主要增长动作", "当前风险/问题", "家长/市场特点", "竞品/周边情况", "需要总部支持", "更新时间", "填写人", "敏感等级", "备注"],
        "example": ["十二小", "王春梅", "校长+2教练", "幼儿/小学篮球班", "周边小学家庭", "写月度目标", "转介绍/续费/地推", "场地/满班/续费风险", "家长重视...", "周边机构...", "物料/教练/活动", "2026-05-25", "王春梅", "内部", "尽量具体"],
        "validations": {0: CAMPUSES, 13: SENSITIVITY},
    },
    {
        "title": "06人员职责汇报",
        "purpose": "确认岗位职责、汇报关系、实际负责人和花名册是否一致。",
        "headers": ["校区/部门", "姓名", "岗位", "直接上级", "实际工作负责人", "核心职责1", "核心职责2", "核心职责3", "是否需要填日报", "日报角色", "是否与花名册一致", "需要调整的关系", "更新时间", "填写人", "敏感等级", "备注"],
        "example": ["中海环宇", "陈佳驹", "教练", "王涛", "李贺/王涛请确认", "课程交付", "重点学员跟进", "续费配合", "是", "教练", "待确认", "如需改上级请写", "2026-05-25", "李贺", "内部", "这张用于校准实际管理"],
        "validations": {0: CAMPUSES, 8: YES_NO, 9: ["校长", "教练", "顾问", "不填日报", "待确认"], 10: YES_NO, 14: SENSITIVITY},
    },
    {
        "title": "07营销SOP",
        "purpose": "收集短视频、私域、活动、转介绍、地推、家长沟通等标准动作。",
        "headers": ["校区/部门", "SOP名称", "场景", "目标", "触发条件", "步骤1", "步骤2", "步骤3", "关键话术/模板", "负责人", "频率", "检查标准", "原文件路径", "是否当前执行", "敏感等级", "备注"],
        "example": ["全公司", "短视频发布SOP", "短视频", "获取线索/品牌曝光", "每周内容计划", "选题", "拍摄", "发布+复盘", "话术或脚本路径", "黄泳翔", "每周", "发布数量/线索数", "文件路径", "是", "内部", "动作越具体越好"],
        "validations": {0: CAMPUSES, 13: YES_NO, 14: SENSITIVITY},
    },
    {
        "title": "08复盘库",
        "purpose": "沉淀活动、校区、政策、日报系统、营销动作的复盘，避免每次从零开始。",
        "headers": ["复盘类型", "主题", "校区/部门", "时间范围", "负责人", "目标", "实际结果", "做对了什么", "问题/踩坑", "下次改进动作", "是否形成SOP", "相关文件路径", "可公开程度", "敏感等级", "备注"],
        "example": ["活动复盘", "三周年活动", "全公司", "2026-05-06至2026-06-30", "郭仲奇", "招生/续费/品牌", "活动结束后填写", "写有效动作", "写真实问题", "写可执行动作", "待确认", "文件路径", "内部", "内部", "复盘不要只写好话"],
        "validations": {2: CAMPUSES, 10: YES_NO, 12: ["公开", "内部", "只限管理层", "敏感"], 13: SENSITIVITY},
    },
]


def style_sheet(ws, headers, purpose):
    dark = "1E2A3B"
    gold = "C47B1F"
    light = "F5F7FA"
    thin = Side(style="thin", color="D9DEE7")

    ws.freeze_panes = "A4"
    ws.sheet_view.showGridLines = False
    ws["A1"] = ws.title
    ws["A1"].font = Font(bold=True, size=16, color=dark)
    ws["A2"] = purpose
    ws["A2"].font = Font(size=11, color="4B5563")
    ws["A2"].alignment = Alignment(wrap_text=True)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=min(len(headers), 8))
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=min(len(headers), 8))

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=dark)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)

    for row in range(4, 104):
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=row, column=col)
            cell.fill = PatternFill("solid", fgColor="FFFFFF" if row % 2 else light)
            cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    for col, header in enumerate(headers, 1):
        width = max(12, min(32, len(header) * 2 + 6))
        if header in {"核心规则", "计算口径", "操作步骤", "当前风险/问题", "关键话术/模板", "下次改进动作", "备注"}:
            width = 30
        ws.column_dimensions[get_column_letter(col)].width = width

    ws.row_dimensions[1].height = 26
    ws.row_dimensions[2].height = 42
    ws.row_dimensions[3].height = 34

    ws.auto_filter.ref = f"A3:{get_column_letter(len(headers))}103"

    note = ws.cell(row=104, column=1, value="填写提醒：不确定就写“待确认”；涉及手机号、个人工资、家长联系方式等敏感明细，先写源文件路径和字段，不要直接大面积复制。")
    note.font = Font(color=gold, bold=True)
    ws.merge_cells(start_row=104, start_column=1, end_row=104, end_column=min(len(headers), 8))


def add_validations(ws, validations, headers):
    for zero_based_col, values in validations.items():
        col_letter = get_column_letter(zero_based_col + 1)
        formula = '"' + ",".join(values) + '"'
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{col_letter}4:{col_letter}103")


def build_workbook():
    wb = Workbook()
    ws = wb.active
    ws.title = "填写说明"
    ws.sheet_view.showGridLines = False
    rows = [
        ["鲸锐体育 OB 知识库资料采集表", ""],
        ["更新时间", str(date.today())],
        ["用途", "让各校区把最值得同步进 Obsidian 的 8 类资料先按统一格式填好。"],
        ["填写原则", "填当前真实执行情况；不确定写待确认；敏感资料优先写路径和字段，不直接复制明细。"],
        ["交付方式", "各校区填完后，把 Excel 发回给郭仲奇或放到指定资料收集目录。"],
        ["8 类表单", "当前执行政策 / 薪酬绩效规则 / 私域名单索引 / 日报系统运营手册 / 校区经营档案 / 人员职责汇报 / 营销SOP / 复盘库"],
    ]
    for r, row in enumerate(rows, 1):
        ws.append(row)
        ws.cell(r, 1).font = Font(bold=True, color="1E2A3B")
        ws.cell(r, 2).alignment = Alignment(wrap_text=True)
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 90

    for item in SHEETS:
        sheet = wb.create_sheet(item["title"])
        style_sheet(sheet, item["headers"], item["purpose"])
        for col, value in enumerate(item["example"], 1):
            cell = sheet.cell(row=4, column=col, value=value)
            cell.font = Font(color="6B7280", italic=True)
        add_validations(sheet, item["validations"], item["headers"])

    wb.save(XLSX_PATH)


def build_single_workbooks():
    SPLIT_DIR.mkdir(parents=True, exist_ok=True)
    for item in SHEETS:
        wb = Workbook()
        ws = wb.active
        ws.title = item["title"]
        style_sheet(ws, item["headers"], item["purpose"])
        for col, value in enumerate(item["example"], 1):
            cell = ws.cell(row=4, column=col, value=value)
            cell.font = Font(color="6B7280", italic=True)
        add_validations(ws, item["validations"], item["headers"])

        info = wb.create_sheet("填写说明", 0)
        info.sheet_view.showGridLines = False
        info_rows = [
            ["表格名称", item["title"]],
            ["用途", item["purpose"]],
            ["填写原则", "填当前真实执行情况；不确定写“待确认”；敏感明细优先写源文件路径和字段。"],
            ["回收方式", "填完后发回给郭仲奇或放到指定资料收集目录，由 Codex 统一整理进 Obsidian。"],
        ]
        for row in info_rows:
            info.append(row)
        for r in range(1, len(info_rows) + 1):
            info.cell(r, 1).font = Font(bold=True, color="1E2A3B")
            info.cell(r, 2).alignment = Alignment(wrap_text=True)
        info.column_dimensions["A"].width = 16
        info.column_dimensions["B"].width = 90

        filename = f"鲸锐体育_OB资料采集_{item['title']}_20260525.xlsx"
        wb.save(SPLIT_DIR / filename)


def build_html():
    cards = []
    for item in SHEETS:
        fields = "".join(f"<li>{escape(h)}</li>" for h in item["headers"])
        cards.append(
            f"""
            <section class="card">
              <h2>{escape(item["title"])}</h2>
              <p>{escape(item["purpose"])}</p>
              <details><summary>需要填写的字段</summary><ul>{fields}</ul></details>
            </section>
            """
        )

    split_links = "".join(
        f"<li><code>{escape(str(SPLIT_DIR / ('鲸锐体育_OB资料采集_' + item['title'] + '_20260525.xlsx')))}</code></li>"
        for item in SHEETS
    )
    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>鲸锐体育 OB 知识库资料采集表填写说明</title>
  <style>
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; color:#1e2a3b; background:#f6f7f9; line-height:1.65; }}
    header {{ background:#1e2a3b; color:white; padding:40px 24px; }}
    main {{ max-width:1080px; margin:0 auto; padding:28px 20px 48px; }}
    h1 {{ margin:0 0 10px; font-size:30px; }}
    h2 {{ margin:0 0 8px; font-size:20px; }}
    .meta {{ color:#d9dee7; margin:0; }}
    .notice {{ background:#fff7ed; border:1px solid #f1c27d; padding:16px 18px; border-radius:8px; margin-bottom:20px; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:16px; }}
    .card {{ background:white; border:1px solid #d9dee7; border-radius:8px; padding:18px; }}
    summary {{ cursor:pointer; color:#9a5a12; font-weight:700; }}
    ul {{ padding-left:22px; }}
    code {{ background:#eef1f5; padding:2px 6px; border-radius:4px; }}
    .path {{ background:white; border:1px solid #d9dee7; padding:14px 16px; border-radius:8px; overflow:auto; }}
  </style>
</head>
<body>
  <header>
    <h1>鲸锐体育 OB 知识库资料采集表填写说明</h1>
    <p class="meta">更新时间：{date.today()} · 用于各校区统一补充 Obsidian 业务记忆资料</p>
  </header>
  <main>
    <div class="notice">
      <strong>填写原则：</strong>填当前真实执行情况；不确定写“待确认”；涉及手机号、个人工资、家长联系方式等敏感明细，先写源文件路径和字段，不要直接复制明细。
    </div>
    <p class="path"><strong>Excel 文件：</strong><code>{escape(str(XLSX_PATH))}</code></p>
    <p class="path"><strong>单独表格目录：</strong><code>{escape(str(SPLIT_DIR))}</code></p>
    <div class="notice">
      <strong>单独分发表：</strong>
      <ul>{split_links}</ul>
    </div>
    <div class="grid">
      {"".join(cards)}
    </div>
  </main>
</body>
</html>
"""
    HTML_PATH.write_text(html, encoding="utf-8")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_workbook()
    build_single_workbooks()
    build_html()
    print(XLSX_PATH)
    print(HTML_PATH)
    print(SPLIT_DIR)


if __name__ == "__main__":
    main()

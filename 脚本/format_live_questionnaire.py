from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUT = Path("/Users/sardguo/Desktop/AI工作台/out/赢在直播课前调查问卷_光耀集团鲸锐体育_排版优化版.docx")

BLUE = "1F4E79"
LIGHT_BLUE = "D9EAF7"
PALE_BLUE = "EEF6FB"
LIGHT_GRAY = "F7F7F7"
BORDER = "B7C9D6"
TEXT = RGBColor(31, 31, 31)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_borders(cell, color=BORDER, size="6"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = qn(f"w:{edge}")
        element = borders.find(tag)
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=120, right=160, bottom=120, left=160):
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.find(qn("w:tcMar"))
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for name, value in (("top", top), ("right", right), ("bottom", bottom), ("left", left)):
        node = margins.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, width_dxa=9360):
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(width_dxa))
    tbl_w.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_font(run, size=10.5, bold=False, color=TEXT):
    run.font.name = "Arial"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def paragraph(cell_or_doc, text="", size=10.5, bold=False, color=TEXT, align=None, space_after=2):
    p = cell_or_doc.add_paragraph()
    if text:
        run = p.add_run(text)
        set_font(run, size=size, bold=bold, color=color)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    return p


def clear_cell(cell):
    for p in list(cell.paragraphs):
        p._element.getparent().remove(p._element)


def write_cell(cell, lines, *, size=10.5, bold_first=False, fill=None, align=None):
    clear_cell(cell)
    if fill:
        set_cell_shading(cell, fill)
    set_cell_borders(cell)
    set_cell_margins(cell)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for i, line in enumerate(lines):
        p = paragraph(cell, line, size=size, bold=(bold_first and i == 0), align=align)
        if i and line[:2] in {"1.", "2.", "3.", "4.", "5."}:
            p.paragraph_format.left_indent = Cm(0.45)
            p.paragraph_format.first_line_indent = Cm(-0.25)


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_font(r, size=14, bold=True, color=RGBColor(31, 78, 121))
    return p


def add_key_value_table(doc, rows):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_width(table)
    write_cell(table.rows[0].cells[0], ["项目"], size=10.5, bold_first=True, fill=LIGHT_BLUE, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(table.rows[0].cells[1], ["填写内容"], size=10.5, bold_first=True, fill=LIGHT_BLUE, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_width(table.rows[0].cells[0], 2100)
    set_cell_width(table.rows[0].cells[1], 7260)
    for label, content in rows:
        cells = table.add_row().cells
        write_cell(cells[0], [label], size=10, bold_first=True, fill=PALE_BLUE)
        write_cell(cells[1], content if isinstance(content, list) else [content], size=10)
        set_cell_width(cells[0], 2100)
        set_cell_width(cells[1], 7260)
    return table


def add_options_table(doc, title, options, extra=None):
    paragraph(doc, title, size=11.5, bold=True, color=RGBColor(31, 78, 121), space_after=4)
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    set_table_width(table, 5200)
    write_cell(table.rows[0].cells[0], ["选项"], size=10, bold_first=True, fill=LIGHT_BLUE, align=WD_ALIGN_PARAGRAPH.CENTER)
    write_cell(table.rows[0].cells[1], ["选择"], size=10, bold_first=True, fill=LIGHT_BLUE, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_width(table.rows[0].cells[0], 4200)
    set_cell_width(table.rows[0].cells[1], 1000)
    for opt, checked in options:
        cells = table.add_row().cells
        write_cell(cells[0], [opt], size=10)
        write_cell(cells[1], ["√" if checked else ""], size=12, bold_first=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_width(cells[0], 4200)
        set_cell_width(cells[1], 1000)
    if extra:
        p = paragraph(doc, extra, size=10, color=RGBColor(80, 80, 80), space_after=8)
        p.paragraph_format.left_indent = Cm(0.2)
    return table


def add_answer_block(doc, question, answer_lines):
    paragraph(doc, question, size=11.5, bold=True, color=RGBColor(31, 78, 121), space_after=4)
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_width(table)
    write_cell(table.rows[0].cells[0], answer_lines, size=10, fill=LIGHT_GRAY)
    set_cell_width(table.rows[0].cells[0], 9360)
    paragraph(doc, "", space_after=2)
    return table


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.6)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    normal.font.size = Pt(10.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)
    r = title.add_run("《赢在直播》课前调研问卷")
    set_font(r, size=20, bold=True, color=RGBColor(31, 78, 121))

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    r = subtitle.add_run("光耀集团 · 鲸锐体育运动有限公司")
    set_font(r, size=11.5, bold=True, color=RGBColor(90, 90, 90))

    intro = doc.add_table(rows=1, cols=1)
    set_table_width(intro)
    write_cell(
        intro.rows[0].cells[0],
        ["欢迎您参加《赢在直播》课程。以下内容基于鲸锐体育当前多校区青少儿体育培训业务填写，便于课程老师提前了解我们的直播目标、落地难点和期待解决的问题。"],
        size=10.5,
        fill=PALE_BLUE,
    )

    add_section_heading(doc, "一、学员 / 企业基本信息")
    add_key_value_table(doc, [
        ("参课人数", "1-2 人（以总经理/运营负责人参课为主，可按培训安排调整）"),
        ("参课学员", "郭仲奇（光耀集团·鲸锐体育运动有限公司 总经理/运营负责人）"),
        ("公司名称", "光耀集团·鲸锐体育运动有限公司"),
        ("公司人数", "约 50-100 人（含各校区教练、顾问、运营和管理团队，精确人数以最新 HR 口径为准）"),
        ("企业所在城市", "宁夏银川 / 吴忠"),
        ("年营业额", "不便在问卷中填写精确金额，可现场沟通大致经营规模和校区结构"),
        ("主营产品介绍", "青少年体育培训机构，以小篮球培训为主，覆盖多校区常规课程、寒暑假集训、亲子活动、校区赛事、NYBO 等赛事组织与学员成长服务。当前运营 8 个校区，主要服务 4-15 岁青少年及家长。"),
        ("为什么要做直播", "希望把直播作为本地招生、品牌曝光、家长信任建立和活动转化的工具。鲸锐体育线下校区多、课程和赛事场景丰富，但过去内容更多停留在短视频/朋友圈展示，缺少稳定的直播承接机制。希望通过直播把试听课、训练营、赛事活动、家长课堂和校区日常更直接地触达本地家长。"),
        ("直播目标", [
            "1. 建立可复制的校区直播 SOP，让各校区能围绕试听招募、续费沟通、活动报名稳定开播。",
            "2. 提升本地家长对鲸锐体育课程体系、教练团队和训练成果的信任。",
            "3. 形成直播获客线索到私域、到体验课、到成交/续费的闭环。",
            "4. 探索赛事、亲子活动、寒暑假营等专项产品的直播转化打法。",
        ]),
        ("未来变现方式", "主要通过本地生活式转化变现：直播间引导领取体验课、训练营优惠名额、亲子活动/赛事报名权益，再由企微/社群/校区顾问跟进成交；中长期希望沉淀标准化直播话术、套餐权益和转化数据，支撑校区招生、老生续费、转介绍和赛事活动报名。"),
        ("主要痛点", [
            "1. 团队直播经验不足，校区负责人、顾问、教练之间分工和节奏不清晰。",
            "2. 不知道青少儿体育培训直播该讲什么、怎么讲，缺少适合家长决策的脚本和话术。",
            "3. 直播间流量、停留、转化链路不稳定，短视频内容与直播承接没有形成体系。",
            "4. 多校区落地难，需要简单、可复制、低成本的直播 SOP 和复盘机制。",
            "5. 课程、赛事、活动等产品卖点很多，但还没有整理成直播间可直接使用的权益包和成交模型。",
        ]),
        ("平台账号", "已有/计划重点使用抖音、视频号等平台，账号以“鲸锐体育”品牌及各校区本地账号为主；具体账号名称和粉丝数建议培训现场以最新后台数据为准补充。"),
    ])

    add_section_heading(doc, "二、课程关注问题调研")
    add_options_table(
        doc,
        "1. 您的企业属于以下哪类？",
        [("批发", False), ("品牌方", False), ("本地生活", True), ("电商", False)],
        "其他补充：青少儿体育培训 / 校区连锁 / 赛事活动",
    )
    add_options_table(
        doc,
        "2. 您所属行业是什么类目？",
        [("制造业", False), ("服饰", False), ("大快消", False), ("餐饮", False)],
        "其他补充：教育培训 / 体育培训 / 青少儿篮球",
    )
    add_options_table(
        doc,
        "3. 您期待本次课程解决哪些问题？",
        [("团队体系", True), ("落地 SOP", True), ("运营能力", True), ("直播话术", True), ("落地计划", True)],
        "其他补充：本地家长线索获取、私域承接、体验课转化、赛事 / 活动直播转化、多校区复制和复盘机制",
    )

    add_section_heading(doc, "三、开放问题")
    add_answer_block(doc, "4. 目前在抖音、快手、视频号上是否有您的竞争对手？", [
        "有。抖音、视频号上有不少本地篮球培训、体适能、少儿运动类机构，以及部分校区化运营的体育培训账号在做内容和直播。",
        "值得关注的类型：本地青少儿篮球培训机构账号、少儿体适能机构账号、赛事/训练营组织方账号、做家长教育和运动成长科普的教练个人号。",
        "希望课程中老师能帮助我们判断：鲸锐体育这类多校区青少儿篮球机构，应该模仿哪类账号结构，哪些内容适合做直播前置种草，哪些直播内容更适合成交。",
    ])
    add_answer_block(doc, "5. 您公司目前是否有直播场地了？计划在哪里开展直播？", [
        "目前具备线下校区、篮球训练场馆和办公室/接待区等可直播场景。计划优先选择一个相对安静、光线稳定、能展示课程/教具/训练成果的校区空间作为样板直播点，面积约 10-30 平米即可启动；赛事、亲子活动、公开课等场景可做阶段性户外或场馆直播。",
    ])
    add_answer_block(doc, "6. 您公司目前是否需要外部团队入企赋能？", [
        "需要。希望外部团队先帮助建立适合鲸锐体育的直播定位、账号矩阵建议、直播间流程、岗位分工、话术脚本、转化链路和复盘表；后续以“培训 + 陪跑 + 样板校区打磨”的方式，让内部团队能独立复制到多个校区。",
    ])

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("光耀集团 · 鲸锐体育｜《赢在直播》课前调研问卷")
    set_font(r, size=8.5, color=RGBColor(120, 120, 120))

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()

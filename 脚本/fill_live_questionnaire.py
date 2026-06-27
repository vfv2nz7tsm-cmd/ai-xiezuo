from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK


SRC = Path("/Users/sardguo/Downloads/《赢在直播》课前调查问卷(1).docx")
OUT = Path("/Users/sardguo/Desktop/AI工作台/out/赢在直播课前调查问卷_光耀集团鲸锐体育_已填写.docx")


def set_cell_text(cell, lines):
    cell.text = ""
    p = cell.paragraphs[0]
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break(WD_BREAK.LINE)
        p.add_run(line)


def set_mark(cell, checked):
    set_cell_text(cell, ["√" if checked else ""])


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document(SRC)
    tables = doc.tables

    base = tables[0]
    answers = {
        0: ["参课人数：1-2 人（以总经理/运营负责人参课为主，可按培训安排调整）"],
        1: [
            "参课学员姓名—分别是（请在姓名后方标注所任岗位）：",
            "郭仲奇（光耀集团·鲸锐体育运动有限公司 总经理/运营负责人）",
        ],
        2: ["公司名称：光耀集团·鲸锐体育运动有限公司"],
        3: ["企业所在城市：宁夏银川/吴忠"],
        4: [
            "主营产品介绍：",
            "青少年体育培训机构，以小篮球培训为主，覆盖多校区常规课程、寒暑假集训、亲子活动、校区赛事、NYBO 等赛事组织与学员成长服务。当前运营 8 个校区，主要服务 4-15 岁青少年及家长。",
        ],
        5: [
            "为什么要做直播：",
            "希望把直播作为本地招生、品牌曝光、家长信任建立和活动转化的工具。鲸锐体育线下校区多、课程和赛事场景丰富，但过去内容更多停留在短视频/朋友圈展示，缺少稳定的直播承接机制。希望通过直播把试听课、训练营、赛事活动、家长课堂和校区日常更直接地触达本地家长。",
        ],
        6: [
            "希望通过做直播达成什么目标：",
            "1. 建立可复制的校区直播 SOP，让各校区能围绕试听招募、续费沟通、活动报名稳定开播。",
            "2. 提升本地家长对鲸锐体育课程体系、教练团队和训练成果的信任。",
            "3. 形成直播获客线索到私域、到体验课、到成交/续费的闭环。",
            "4. 探索赛事、亲子活动、寒暑假营等专项产品的直播转化打法。",
        ],
        7: [
            "未来希望如何通过直播变现：",
            "主要通过本地生活式转化变现：直播间引导领取体验课、训练营优惠名额、亲子活动/赛事报名权益，再由企微/社群/校区顾问跟进成交；中长期希望沉淀标准化直播话术、套餐权益和转化数据，支撑校区招生、老生续费、转介绍和赛事活动报名。",
        ],
        8: [
            "做直播主要痛点或者困难：",
            "1. 团队直播经验不足，校区负责人、顾问、教练之间分工和节奏不清晰。",
            "2. 不知道青少儿体育培训直播该讲什么、怎么讲，缺少适合家长决策的脚本和话术。",
            "3. 直播间流量、停留、转化链路不稳定，短视频内容与直播承接没有形成体系。",
            "4. 多校区落地难，需要简单、可复制、低成本的直播 SOP 和复盘机制。",
            "5. 课程、赛事、活动等产品卖点很多，但还没有整理成直播间可直接使用的权益包和成交模型。",
        ],
        9: [
            "目前是否注册抖音\\快手\\视频号的账号（名字、粉丝数）：",
            "已有/计划重点使用抖音、视频号等平台，账号以“鲸锐体育”品牌及各校区本地账号为主；具体账号名称和粉丝数建议培训现场以最新后台数据为准补充。",
        ],
    }

    for row_idx, lines in answers.items():
        set_cell_text(base.rows[row_idx].cells[0], lines)

    set_cell_text(base.rows[2].cells[1], ["公司人数：约 50-100 人（含各校区教练、顾问、运营和管理团队，精确人数以最新 HR 口径为准）"])
    set_cell_text(base.rows[3].cells[1], ["年营业额：不便在问卷中填写精确金额，可现场沟通大致经营规模和校区结构"])

    category = tables[1]
    for idx in range(1, 5):
        set_mark(category.rows[idx].cells[1], idx == 3)
    set_cell_text(category.rows[5].cells[0], ["其他请补充：青少儿体育培训/校区连锁/赛事活动"])

    industry = tables[2]
    for idx in range(1, 5):
        set_mark(industry.rows[idx].cells[1], False)
    set_cell_text(industry.rows[5].cells[0], ["其他请补充：教育培训/体育培训/青少儿篮球"])

    focus = tables[3]
    for idx in range(1, 6):
        set_mark(focus.rows[idx].cells[1], True)
    set_cell_text(focus.rows[6].cells[0], ["其他请补充：本地家长线索获取、私域承接、体验课转化、赛事/活动直播转化、多校区复制和复盘机制"])

    set_cell_text(tables[4].rows[1].cells[0], [
        "有。抖音、视频号上有不少本地篮球培训、体适能、少儿运动类机构，以及部分校区化运营的体育培训账号在做内容和直播。",
        "值得关注的类型：本地青少儿篮球培训机构账号、少儿体适能机构账号、赛事/训练营组织方账号、做家长教育和运动成长科普的教练个人号。",
        "希望课程中老师能帮助我们判断：鲸锐体育这类多校区青少儿篮球机构，应该模仿哪类账号结构，哪些内容适合做直播前置种草，哪些直播内容更适合成交。",
    ])
    set_cell_text(tables[5].rows[1].cells[0], [
        "目前具备线下校区、篮球训练场馆和办公室/接待区等可直播场景。计划优先选择一个相对安静、光线稳定、能展示课程/教具/训练成果的校区空间作为样板直播点，面积约 10-30 平米即可启动；赛事、亲子活动、公开课等场景可做阶段性户外或场馆直播。",
    ])
    set_cell_text(tables[6].rows[1].cells[0], [
        "需要。希望外部团队先帮助建立适合鲸锐体育的直播定位、账号矩阵建议、直播间流程、岗位分工、话术脚本、转化链路和复盘表；后续以“培训 + 陪跑 + 样板校区打磨”的方式，让内部团队能独立复制到多个校区。",
    ])

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()

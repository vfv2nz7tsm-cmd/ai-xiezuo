from html import escape
from pathlib import Path

from openpyxl import load_workbook


SRC = Path("/Users/sardguo/Downloads/宣传文案.xlsx")
OUT_DIR = Path("/Volumes/Lexar2T/鲸锐体育/营销/40天宣传生图提示词_20260526")
MD_OUT = OUT_DIR / "鲸锐体育_40天宣传海报_nanobanana生图提示词_20260526.md"
HTML_OUT = OUT_DIR / "鲸锐体育_40天宣传海报_nanobanana生图提示词_20260526.html"

scenes = [
    "清晨阳光洒进儿童篮球馆，几个 4-8 岁孩子在彩色标志桶之间奔跑跳跃，教练微笑引导，画面表现现代孩子需要更多科学运动",
    "明亮体能测试区，一个孩子外表健康但在平衡木和敏捷梯前认真练习，旁边有友善教练记录动作，突出隐藏体能短板被发现",
    "童年黄金窗口期的视觉隐喻，孩子沿着彩虹跑道向前冲，身后是逐渐关闭的柔光时间门，画面积极不焦虑",
    "阳光篮球场上，一颗小种子长成强壮幼苗，孩子通过运球、跳跃、攀爬释放潜能，强调基因之外还要训练",
    "活力训练课里，偏胖孩子开心完成低强度跨栏和运球，教练和同伴鼓掌，表达从小建立健康体态",
    "孩子在彩色敏捷梯上做协调练习，篮球、跳绳、软垫形成丰富动线，画面突出协调性可以更稳定",
    "左侧是无规则玩耍，右侧是教练设计的趣味闯关训练，同一个孩子在右侧更开心更专注，形成清晰对比",
    "孩子从沙发旁站起，走向阳光充足的训练场，和同伴一起做游戏化热身，表达主动性来自持续培养",
    "体质偏弱的孩子在安全软垫上完成轻量跳跃，脸上有自信笑容，阳光和绿色能量线环绕身体",
    "孩子不是职业运动员，而是在篮球馆里收获力量、专注、社交和自信，画面有学习书本与篮球共存",
    "童年黄金期主题，孩子脚踩彩虹弹力跑道，动作包含跑、跳、投、爬，背景有温暖的成长刻度",
    "运动能力一般的孩子通过一次次练习越过小障碍，画面从左到右呈现进步轨迹，情绪积极",
    "外表结实的孩子在核心训练和平衡训练中认真练习，画面用半透明运动能力仪表盘表现内在能力",
    "被动等待与及时开始的对比构图，一边是灰暗等待椅，一边是彩色训练场，孩子踏入阳光区域",
    "孩子像小太阳一样在训练中发光，教练帮助他做拉伸、跳跃、敏捷练习，表达健康也需要维护",
    "瘦小孩子和结实孩子一起完成同样有趣的基础体能闯关，突出不同体型都需要体能储备",
    "第一次体验运动乐趣的孩子投进彩色小篮球，同伴欢呼，兴趣像彩色烟花一样绽放",
    "活泼孩子在教练引导下把能量转化为有规则的运动，彩色箭头把乱跑变成清晰路线",
    "普通孩子也能拥有健康底盘，画面为篮球、书包、睡眠、笑脸组成的健康基础金字塔",
    "现在看似健康的孩子在阳光训练场做基础筛查和训练，背景有未来成长路标，表达提前储备",
    "书本与运动鞋并排发光，孩子完成运动后精神饱满地读书，画面强调身体是学习底盘",
    "孩子运动后大脑像被点亮的星图，蓝天阳光、彩色氧气线条进入脑海，表现运动供氧提升学习状态",
    "学霸型孩子穿运动服在篮球场完成投篮，旁边漂浮书本、奖章和思维火花，打破运动头脑简单偏见",
    "作业桌旁的孩子先做 20 分钟趣味运动，回来后专注写作业，画面用明亮前后对比表现效率提升",
    "体育不再是副科，孩子站在阳光操场中央，脚下是健康、学习、自信三个彩色基石",
    "孩子放下久坐姿势，加入充满颜色的运动游戏，大脑图标变得明亮灵活，表达越运动越聪明",
    "加油站隐喻，孩子在运动加油站补充能量后奔向学习赛道，篮球和书本共同出现",
    "爱运动的孩子在课堂和球场之间自信切换，背景是彩色成绩曲线向上，整体真实积极",
    "傍晚运动后孩子进入柔和睡眠，梦境里有星星、篮球和舒展身体，表达运动改善睡眠质量",
    "科学运动像放松按钮，学习疲惫的孩子在彩色训练游戏中释放压力，表情从紧绷变轻松",
    "孩子一手拿书一手运球，身后是阳光校园和篮球馆，展示学霸也可以是运动高手",
    "一周体育课日历被放大，旁边孩子在课外体能课补足运动量，画面有清楚但不复杂的时间感",
    "脑子累了身体动起来，孩子离开题海，在彩色敏捷梯上恢复活力，回到书桌时眼神明亮",
    "普通学习路线的孩子练习基础体能，画面把运动能力和竞技体育分成两条路标，强调基础能力",
    "孩子在专业指导下做跳跃、拉伸和篮球基础动作，身旁骨骼成长线像阳光藤蔓向上延伸",
    "教练纠正孩子跳跃落地姿势，软垫、标志桶、笑脸贴纸营造安全课堂，突出专业指导避免受伤",
    "公园玩耍和专业训练的对比，训练区有目标、节奏和反馈，孩子玩得开心但动作更规范",
    "家庭客厅蹦跳与明亮训练场对比，训练场有空间、强度和专业器材，画面积极提醒",
    "孩子对着视频练习动作出现偏差，教练在真实课堂中温和纠正，彩色对齐线表现反馈价值",
    "专业体能课不是简单跑跳，画面展示速度、力量、平衡、柔韧、协调五个趣味训练站，孩子开心闯关",
]


def load_copy():
    wb = load_workbook(SRC, data_only=True)
    ws = wb["Sheet2"]
    rows = []
    for row in ws.iter_rows(values_only=True):
        vals = [str(v).strip() for v in row if v is not None and str(v).strip()]
        if vals:
            rows.append(" | ".join(vals))
    return rows[:40], len(rows)


def make_prompt(day, copy, scene):
    headline = copy.split("——", 1)[-1].replace("！", "").replace("!", "")
    return (
        f"为鲸锐体育儿童体能/少儿篮球训练制作第 {day:02d} 天宣传海报。"
        f"核心主题：{headline}。"
        f"画面：{scene}。"
        "整体风格必须阳光、色彩绚烂、有趣、夺目，适合朋友圈、小红书和家长社群传播；"
        "高饱和但高级的彩虹运动色，明亮自然光，干净通透的商业海报质感，真实儿童运动摄影与轻微插画能量线结合；"
        "主体为中国儿童与专业少儿体能教练，孩子表情开心、自信、投入，不要制造恐惧感；"
        "构图为竖版 3:4，中心主体清晰，前景有篮球、敏捷梯、标志桶、软垫等儿童体能训练元素，背景简洁有空间感；"
        "海报上方预留醒目标题区，下方预留少量副标题和品牌信息区。"
        f"建议海报文字：主标题“{headline}”，副标题“鲸锐体育儿童体能训练，让孩子在运动中长出健康、自信和专注”。"
        "不要生成密集小字，不要英文乱码，不要夸张肌肉，不要成人健身房风格，不要灰暗压抑，不要医疗恐吓，不要让孩子受伤或哭泣。"
    )


def render_md(items):
    lines = [
        "# 鲸锐体育 40 天宣传海报 nanobanana 生图提示词",
        "",
        "- 来源文件：`/Users/sardguo/Downloads/宣传文案.xlsx`",
        "- 取数口径：`Sheet2` 前 40 条非空文案；源表共 69 条非空文案。",
        "- 统一风格：阳光、色彩绚烂、有趣、夺目；儿童体能/少儿篮球训练；竖版 3:4。",
        "- 使用方式：每天复制当天“nanobanana 提示词”整段给生图工具；如工具支持负面提示词，可把最后一句“不要...”单独放入负面提示词。",
        "",
    ]
    for i, copy in enumerate(items, 1):
        lines.extend([
            f"## Day {i:02d}",
            "",
            f"**原文案：** {copy}",
            "",
            "**nanobanana 提示词：**",
            "",
            make_prompt(i, copy, scenes[i - 1]),
            "",
        ])
    return "\n".join(lines)


def render_html(items):
    cards = []
    for i, copy in enumerate(items, 1):
        prompt = make_prompt(i, copy, scenes[i - 1])
        cards.append(
            f"""
            <section class="card">
              <div class="day">DAY {i:02d}</div>
              <h2>{escape(copy)}</h2>
              <h3>nanobanana 提示词</h3>
              <p>{escape(prompt)}</p>
            </section>
            """
        )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>鲸锐体育 40 天宣传海报 nanobanana 生图提示词</title>
  <style>
    :root {{
      --ink: #102033;
      --muted: #59708a;
      --blue: #1479ff;
      --orange: #ff8a1f;
      --pink: #ff3f8f;
      --green: #25c46b;
      --paper: #fffdf7;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", Arial, sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at 8% 8%, rgba(255, 204, 64, .55), transparent 24%),
        radial-gradient(circle at 92% 12%, rgba(255, 63, 143, .32), transparent 26%),
        radial-gradient(circle at 16% 94%, rgba(37, 196, 107, .28), transparent 28%),
        linear-gradient(135deg, #f6fbff 0%, #fff8e8 48%, #f7fff6 100%);
    }}
    header {{
      padding: 56px 7vw 28px;
      max-width: 1180px;
      margin: 0 auto;
    }}
    h1 {{
      margin: 0 0 14px;
      font-size: clamp(32px, 5vw, 58px);
      line-height: 1.04;
      letter-spacing: 0;
    }}
    .lead {{
      max-width: 860px;
      color: var(--muted);
      font-size: 18px;
      line-height: 1.8;
      margin: 0;
    }}
    main {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 20px 7vw 72px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 18px;
    }}
    .card {{
      background: rgba(255, 255, 255, .86);
      border: 1px solid rgba(20, 121, 255, .13);
      border-radius: 8px;
      padding: 22px;
      box-shadow: 0 18px 42px rgba(16, 32, 51, .08);
    }}
    .day {{
      display: inline-block;
      color: white;
      font-weight: 800;
      font-size: 13px;
      padding: 7px 10px;
      border-radius: 999px;
      background: linear-gradient(90deg, var(--blue), var(--pink), var(--orange));
      margin-bottom: 14px;
    }}
    h2 {{
      font-size: 18px;
      line-height: 1.55;
      margin: 0 0 18px;
    }}
    h3 {{
      margin: 0 0 8px;
      font-size: 14px;
      color: var(--blue);
    }}
    p {{
      margin: 0;
      line-height: 1.75;
      font-size: 15px;
    }}
    @media print {{
      body {{ background: white; }}
      main {{ display: block; }}
      .card {{ break-inside: avoid; margin-bottom: 14px; box-shadow: none; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>鲸锐体育 40 天宣传海报 nanobanana 生图提示词</h1>
    <p class="lead">来源为宣传文案 Excel 的 Sheet2 前 40 条非空文案。每一天都按“阳光、色彩绚烂、有趣、夺目”的儿童体能/少儿篮球海报方向生成，可直接复制到 nanobanana。</p>
  </header>
  <main>
    {''.join(cards)}
  </main>
</body>
</html>
"""


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items, total = load_copy()
    if len(items) != 40:
        raise RuntimeError(f"expected 40 items, got {len(items)}")
    MD_OUT.write_text(render_md(items), encoding="utf-8")
    HTML_OUT.write_text(render_html(items), encoding="utf-8")
    print(f"source_total={total}")
    print(f"generated={len(items)}")
    print(MD_OUT)
    print(HTML_OUT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
from __future__ import annotations

import csv
import html
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


BASE = Path("/Users/sardguo/Desktop/鲸锐工作台/营销/短视频直播周报")
OUT = BASE / "20260628_鲸锐体育短视频直播总汇总"
DATE = "2026-06-28"


def n(value) -> int | None:
    if value is None:
        return None
    s = str(value).strip().replace(",", "").replace("，", "")
    if not s or s in {"未知", "未拆分", "不详", "None"}:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def fmt(value) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, float):
        if value.is_integer():
            return f"{int(value):,}"
        return f"{value:,.1f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fields})


def first(row: dict, *keys: str):
    for key in keys:
        val = row.get(key)
        if val not in (None, ""):
            return val
    return ""


def norm_summary(row: dict, source: str) -> dict:
    name = first(row, "校区", "归属")
    if name == "鲸锐体育合计":
        return {}
    is_platform = name == "平台主账号"

    video_count = first(row, "短视频发布条数", "内容发布合计", "可确认作品数")
    if not video_count:
        dy_known = n(row.get("抖音已知视频数"))
        xhs_known = n(row.get("小红书文案数"))
        shipinhao = n(row.get("视频号视频数"))
        if dy_known is not None or xhs_known is not None or shipinhao is not None:
            video_count = (dy_known or 0) + (xhs_known or 0) + (shipinhao or 0)

    play = first(row, "短视频总播放量", "作品浏览量", "播放量保守下限", "可见播放量合计")
    if not play:
        play = row.get("抖音已知播放量", "")

    avg_play = first(row, "短视频平均播放量", "总内容均播", "抖音已知均播")
    if not avg_play:
        p = n(play)
        v = n(video_count)
        avg_play = round(p / v) if p is not None and v else ""

    live_sessions = first(row, "直播场次", "抖音已知直播数")
    live_hours = row.get("直播时长小时", "")

    return {
        "统计日期": row.get("统计日期", DATE),
        "对象类型": "平台主账号" if is_platform else "校区",
        "对象": name,
        "统计范围": row.get("统计范围", ""),
        "人员数": n(row.get("人员数")) or "",
        "账号总数": n(first(row, "账号总数", "平台账号数")) or sum(
            n(row.get(key)) or 0
            for key in ("抖音账号数", "小红书账号数", "视频号账号数", "快手账号数")
        ) or "",
        "抖音账号数": n(row.get("抖音账号数")) or 0,
        "小红书账号数": n(row.get("小红书账号数")) or 0,
        "视频号账号数": n(row.get("视频号账号数")) or 0,
        "快手账号数": n(row.get("快手账号数")) or 0,
        "发布数": n(video_count) if video_count != "" else "",
        "播放量": n(play) if play != "" else "",
        "均播": n(avg_play) if avg_play != "" else "",
        "直播场次": n(live_sessions) if live_sessions != "" else "",
        "直播时长小时": float(live_hours) if str(live_hours).strip() else "",
        "截图数量": n(row.get("截图数量")) or 0,
        "播放口径": row.get("播放量口径", "精确值/用户口径" if not is_platform else "截图可见口径"),
        "备注": row.get("备注", ""),
        "来源目录": source,
    }


def normalize_detail(path: Path, source: str) -> list[dict]:
    rows = read_csv(path)
    out = []
    for row in rows:
        obj = first(row, "校区", "归属") or ("平台主账号" if "平台主账号" in source else "")
        platform = first(row, "平台")
        account = first(row, "账号", "账号名", "抖音账号")
        owner = first(row, "人员", "归属", "运营人", "员工/账号主体")
        videos = first(row, "视频数量", "视频/文案数量", "作品数量", "抖音作品数", "内容发布合计")
        plays = first(row, "播放量", "播放量/曝光量", "作品浏览量", "播放量保守下限")
        live = first(row, "直播场次", "直播数")
        evidence = first(row, "截图证据", "证据来源")
        note = first(row, "备注", "复盘判断")
        readable = first(row, "截图可读数据", "截图可读播放/观看数据", "截图可读发布/作品数据")
        out.append({
            "对象": obj,
            "对象类型": "平台主账号" if obj == "平台主账号" else "校区",
            "平台": platform,
            "人员/归属": owner,
            "账号": account,
            "发布数": n(videos) if videos != "" else "",
            "播放量": n(plays) if plays != "" else "",
            "直播场次": n(live) if live != "" else "",
            "证据": evidence,
            "截图可读信息": readable,
            "备注/判断": note,
            "来源目录": source,
        })
    return out


def platform_account_totals(summary_rows: list[dict]) -> list[dict]:
    rows = []
    campus_rows = [r for r in summary_rows if r["对象类型"] == "校区"]
    platform_map = [
        ("抖音", "抖音账号数"),
        ("小红书", "小红书账号数"),
        ("视频号", "视频号账号数"),
        ("快手", "快手账号数"),
    ]
    for platform, key in platform_map:
        campus_count = sum((r.get(key) or 0) for r in campus_rows if isinstance(r.get(key), int))
        all_count = sum((r.get(key) or 0) for r in summary_rows if isinstance(r.get(key), int))
        rows.append({
            "平台": platform,
            "校区账号数": campus_count,
            "含平台主账号账号数": all_count,
            "备注": "账号数可横向汇总；发布数/播放量存在未拆分校区口径，因此不做平台播放精确合计。",
        })
    return rows


def table_html(rows: list[dict], fields: list[str], numeric: set[str] = frozenset()) -> str:
    head = "".join(f"<th>{html.escape(k)}</th>" for k in fields)
    body = []
    for row in rows:
        cells = []
        for key in fields:
            cls = " class=\"num\"" if key in numeric else ""
            cells.append(f"<td{cls}>{html.escape(fmt(row.get(key, '')))}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def make_html(summary_rows: list[dict], platform_rows: list[dict], detail_rows: list[dict]) -> str:
    campus_rows = [r for r in summary_rows if r["对象类型"] == "校区"]
    all_rows = summary_rows

    def total(rows, key):
        return sum(v for r in rows if isinstance((v := r.get(key)), int))

    campus_play = total(campus_rows, "播放量")
    campus_videos = total(campus_rows, "发布数")
    campus_accounts = total(campus_rows, "账号总数")
    campus_live_known = total(campus_rows, "直播场次")
    total_play = total(all_rows, "播放量")
    total_videos = total(all_rows, "发布数")
    total_accounts = total(all_rows, "账号总数")
    total_live_known = total(all_rows, "直播场次")
    known_live_objects = [r for r in all_rows if isinstance(r.get("直播场次"), int)]
    screenshot_count = total(all_rows, "截图数量")

    rank_rows = sorted(all_rows, key=lambda r: r.get("播放量") if isinstance(r.get("播放量"), int) else -1, reverse=True)
    campus_rank_rows = sorted(campus_rows, key=lambda r: r.get("播放量") if isinstance(r.get("播放量"), int) else -1, reverse=True)
    unknown_notes = [
        "一中校区只提供直播时长 23h，不提供直播场次。",
        "十二小校区播放为保守下限，未提供视频条数和直播数。",
        "吴忠校区未提供直播、小红书、视频号口径。",
        "实验二小校区视频号 66 条未提供播放量；抖音第 4 个账号待补。",
        "平台主账号播放为截图可见口径，不等同后台全量。",
        "湖畔校区未提供小红书账号名及平台拆分。",
    ]

    css = """
:root{--bg:#f6f7f9;--panel:#fff;--ink:#17212b;--muted:#657180;--line:#dce2e8;--blue:#1267c3;--green:#0b7a53;--amber:#fff4df;--amber-line:#ffd899;--red:#b42318}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",Arial,sans-serif;line-height:1.55}.page{width:min(1280px,calc(100% - 32px));margin:0 auto;padding:28px 0 52px}header{padding:22px 0 18px;border-bottom:1px solid var(--line)}.eyebrow{color:var(--blue);font-size:14px;font-weight:700;margin-bottom:8px}h1{margin:0;font-size:clamp(28px,4vw,44px);line-height:1.12;letter-spacing:0}.subtitle{max-width:980px;margin:14px 0 0;color:var(--muted);font-size:16px}.meta{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}.chip{display:inline-flex;align-items:center;min-height:30px;padding:5px 10px;border:1px solid var(--line);border-radius:6px;background:#fff;color:#354251;font-size:13px;white-space:nowrap}section{margin-top:28px}h2{margin:0 0 14px;font-size:22px;line-height:1.25;letter-spacing:0}h3{margin:0 0 8px;font-size:17px;line-height:1.3;letter-spacing:0}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px;min-height:126px}.kpi-label{color:var(--muted);font-size:13px;margin-bottom:8px}.kpi-value{font-size:34px;font-weight:800;line-height:1;letter-spacing:0}.kpi-sub{color:var(--muted);font-size:13px;margin-top:10px}.note{background:var(--amber);border:1px solid var(--amber-line);border-radius:8px;padding:14px 16px;color:#59400f}.note strong{color:#2b2109}table{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden}th,td{padding:10px 11px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left;font-size:13px}th{background:#eef2f6;color:#2e3b49;font-weight:700;white-space:nowrap}tr:last-child td{border-bottom:0}.num{text-align:right;font-variant-numeric:tabular-nums}.two-col{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}.summary-box{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:18px}.summary-box ul{margin:10px 0 0;padding-left:20px}.summary-box li{margin:8px 0}.rank{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.rank-card{background:#fff;border:1px solid var(--line);border-radius:8px;padding:16px}.rank-card .label{font-size:13px;color:var(--muted)}.rank-card .value{font-size:24px;font-weight:800;margin-top:4px}.bar{height:8px;background:#e7edf3;border-radius:999px;overflow:hidden;margin-top:12px}.bar span{display:block;height:100%;background:var(--green)}.warn{color:var(--red);font-weight:700}.footer{margin-top:32px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}@media(max-width:1000px){.grid,.rank{grid-template-columns:1fr 1fr}.two-col{grid-template-columns:1fr}}@media(max-width:680px){.page{width:min(100% - 20px,1280px);padding-top:16px}.grid,.rank{grid-template-columns:1fr}.kpi-value{font-size:30px}table{display:block;overflow-x:auto}th,td{min-width:120px}}
"""
    summary_fields = ["对象类型", "对象", "账号总数", "抖音账号数", "小红书账号数", "视频号账号数", "快手账号数", "发布数", "播放量", "均播", "直播场次", "直播时长小时", "截图数量", "播放口径"]
    rank_fields = ["对象类型", "对象", "发布数", "播放量", "均播", "直播场次", "播放口径"]
    platform_fields = ["平台", "校区账号数", "含平台主账号账号数", "备注"]
    detail_fields = ["对象", "平台", "人员/归属", "账号", "发布数", "播放量", "直播场次", "备注/判断"]
    numeric = {"账号总数", "抖音账号数", "小红书账号数", "视频号账号数", "快手账号数", "发布数", "播放量", "均播", "直播场次", "直播时长小时", "截图数量", "校区账号数", "含平台主账号账号数"}

    top = rank_rows[0]
    campus_top = campus_rank_rows[0]
    avg_known = round(total_play / total_videos) if total_videos else 0
    campus_avg_known = round(campus_play / campus_videos) if campus_videos else 0

    campus_play_wan = campus_play / 10000
    total_play_wan = total_play / 10000

    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>鲸锐体育短视频与直播本周总汇总</title><style>{css}</style></head><body><main class="page"><header><div class="eyebrow">短视频与直播本周总汇总</div><h1>鲸锐体育内容矩阵落地总览</h1><p class="subtitle">合并当前已整理的 8 个校区和 1 个平台主账号。校区合计用于看门店执行，整体合计额外纳入郭仲奇本人运营的平台主账号。不同来源存在文字口径、截图口径、Excel 口径差异，本页已单独标注。</p><div class="meta"><span class="chip">生成日期：{DATE}</span><span class="chip">校区：8 个</span><span class="chip">平台主账号：1 个</span><span class="chip">截图/表格证据：{fmt(screenshot_count)} 份</span></div></header>
<section><h2>一、核心总览</h2><div class="grid"><div class="card"><div class="kpi-label">校区合计播放</div><div class="kpi-value">{fmt(campus_play)}</div><div class="kpi-sub">{len(campus_rows)} 个校区，不含平台主账号</div></div><div class="card"><div class="kpi-label">整体合计播放</div><div class="kpi-value">{fmt(total_play)}</div><div class="kpi-sub">校区 + 平台主账号</div></div><div class="card"><div class="kpi-label">整体发布数</div><div class="kpi-value">{fmt(total_videos)}</div><div class="kpi-sub">已知/可确认作品数</div></div><div class="card"><div class="kpi-label">已知直播场次</div><div class="kpi-value">{fmt(total_live_known)}</div><div class="kpi-sub">仅统计提供场次的对象</div></div></div></section>
<section><div class="note"><strong>关键口径：</strong>校区合计：账号 {fmt(campus_accounts)} 个，发布 {fmt(campus_videos)} 条，播放 {fmt(campus_play)}，已知直播 {fmt(campus_live_known)} 场，已知均播约 {fmt(campus_avg_known)}。整体合计：账号 {fmt(total_accounts)} 个，发布 {fmt(total_videos)} 条，播放 {fmt(total_play)}，已知直播 {fmt(total_live_known)} 场，已知均播约 {fmt(avg_known)}。直播场次不含一中 23 小时、吴忠未知、十二小未知、平台主账号未知。</div></section>
<section><h2>二、排名判断</h2><div class="rank"><div class="rank-card"><div class="label">校区播放第一</div><div class="value">{html.escape(campus_top['对象'])}</div><p>{fmt(campus_top.get('播放量'))} 播放，{fmt(campus_top.get('发布数'))} 条。</p></div><div class="rank-card"><div class="label">整体播放第一</div><div class="value">{html.escape(top['对象'])}</div><p>{fmt(top.get('播放量'))} 播放，口径：{html.escape(str(top.get('播放口径')))}。</p></div><div class="rank-card"><div class="label">发布量第一</div><div class="value">{html.escape(max(all_rows, key=lambda r: r.get('发布数') if isinstance(r.get('发布数'), int) else -1)['对象'])}</div><p>已知发布 {fmt(max(all_rows, key=lambda r: r.get('发布数') if isinstance(r.get('发布数'), int) else -1).get('发布数'))} 条。</p></div></div></section>
<section><h2>三、对象汇总表</h2>{table_html(rank_rows, summary_fields, numeric)}</section>
<section><h2>四、平台拆分</h2>{table_html(platform_rows, platform_fields, numeric)}</section>
<section><h2>五、账号明细</h2>{table_html(detail_rows, detail_fields, numeric)}</section>
<section><h2>六、数据质量说明</h2><div class="two-col"><div class="summary-box"><h3>本次已经可以直接用的结论</h3><ul><li>一中校区 69.49 万播放，明显领先，是当前最大流量来源。</li><li>十二小校区按保守下限至少 16.9 万播放，第二梯队优势明显。</li><li>校区合计播放 {campus_play_wan:.2f} 万；纳入平台主账号后整体为 {total_play_wan:.2f} 万。</li><li>除一中、十二小、吴忠、平台主账号等缺直播场次对象外，已知直播至少 {fmt(total_live_known)} 场。</li></ul></div><div class="summary-box"><h3>后续总复盘前建议补齐</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in unknown_notes)}</ul></div></div></section>
<div class="footer">文件位置：{OUT}/。本页由各校区/平台已整理 CSV 合并生成，排除了二中目录中的早期“鲸锐体育合计”行，避免重复计算。</div></main></body></html>"""


def write_workbook(path: Path, sheets: dict[str, tuple[list[dict], list[str]]]) -> None:
    wb = Workbook()
    default = wb.active
    wb.remove(default)
    header_fill = PatternFill("solid", fgColor="EEF2F6")
    for title, (rows, fields) in sheets.items():
        ws = wb.create_sheet(title[:31])
        ws.append(fields)
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
        for row in rows:
            ws.append([row.get(f, "") for f in fields])
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for idx, field in enumerate(fields, start=1):
            max_len = len(field)
            for cell in ws[get_column_letter(idx)]:
                max_len = max(max_len, len(str(cell.value)) if cell.value is not None else 0)
            ws.column_dimensions[get_column_letter(idx)].width = min(max(max_len + 2, 10), 42)
        for row in ws.iter_rows():
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
    wb.save(path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary_rows = []
    detail_rows = []
    for path in sorted(BASE.glob("20260628_本周落地统计*/校区汇总_20260628.csv")):
        source = path.parent.name
        for row in read_csv(path):
            item = norm_summary(row, source)
            if item:
                asset_dir = path.parent / "assets"
                asset_count = len([p for p in asset_dir.iterdir() if p.is_file()]) if asset_dir.exists() else 0
                if asset_count and not item.get("截图数量"):
                    item["截图数量"] = asset_count
                summary_rows.append(item)
    order = {
        "一中校区": 1,
        "十二小校区": 2,
        "吴忠校区": 3,
        "二中校区": 4,
        "阅海校区": 5,
        "实验二小校区": 6,
        "湖畔校区": 7,
        "中海校区（中海环宇）": 8,
        "平台主账号": 9,
    }
    summary_rows.sort(key=lambda r: order.get(r["对象"], 99))

    for path in sorted(list(BASE.glob("20260628_本周落地统计*/账号明细_20260628.csv")) + list(BASE.glob("20260628_本周落地统计*/账号截图明细_20260628.csv"))):
        detail_rows.extend(normalize_detail(path, path.parent.name))

    platform_rows = platform_account_totals(summary_rows)

    summary_fields = ["统计日期", "对象类型", "对象", "统计范围", "人员数", "账号总数", "抖音账号数", "小红书账号数", "视频号账号数", "快手账号数", "发布数", "播放量", "均播", "直播场次", "直播时长小时", "截图数量", "播放口径", "备注", "来源目录"]
    detail_fields = ["对象", "对象类型", "平台", "人员/归属", "账号", "发布数", "播放量", "直播场次", "证据", "截图可读信息", "备注/判断", "来源目录"]
    platform_fields = ["平台", "校区账号数", "含平台主账号账号数", "备注"]

    write_csv(OUT / "对象汇总_20260628.csv", summary_rows, summary_fields)
    write_csv(OUT / "账号明细汇总_20260628.csv", detail_rows, detail_fields)
    write_csv(OUT / "平台拆分汇总_20260628.csv", platform_rows, platform_fields)
    (OUT / "鲸锐体育_短视频直播本周总汇总_20260628.html").write_text(make_html(summary_rows, platform_rows, detail_rows), encoding="utf-8")
    write_workbook(
        OUT / "鲸锐体育_短视频直播本周总汇总_20260628.xlsx",
        {
            "对象汇总": (summary_rows, summary_fields),
            "平台拆分": (platform_rows, platform_fields),
            "账号明细": (detail_rows, detail_fields),
        },
    )

    print(f"summary_rows={len(summary_rows)}")
    print(f"detail_rows={len(detail_rows)}")
    print(f"platform_rows={len(platform_rows)}")
    print(f"out={OUT}")


if __name__ == "__main__":
    main()

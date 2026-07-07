#!/usr/bin/env python3
"""短视频直播周报录入 + 7 月 GEO 选题批处理（规则模板，不调用 AI API）。"""

from __future__ import annotations

import argparse
import csv
import html
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]
FIXTURES_DIR = WORKSPACE / "脚本" / "fixtures" / "short_video"
DEFAULT_INPUT = FIXTURES_DIR / "input_accounts.csv"
DEFAULT_INPUT_DIR = WORKSPACE / "暂存" / "短视频周报录入"

FIELDS = [
    "campus",
    "platform",
    "account",
    "works",
    "views",
    "lives",
    "live_hours",
    "notes",
    "evidence_path",
]

PLATFORMS = {"抖音", "小红书", "视频号", "快手", "B站", "其他"}
SUSPECT_30D_RE = re.compile(r"前\s*30\s*天|近\s*30\s*天|30\s*天|单场|复盘截图|近一月", re.I)

ALL_CAMPUSES = frozenset(
    {
        "一中校区",
        "二中校区",
        "十二小校区",
        "阅海校区",
        "中海环宇校区",
        "实验二小校区",
        "极速游隼校区",
        "湖畔校区",
        "吴忠万达校区",
        "吴忠金塔校区",
    }
)

CAMPUS_ALIASES: dict[str, str] = {
    "一中": "一中校区",
    "二中": "二中校区",
    "十二小": "十二小校区",
    "12小": "十二小校区",
    "阅海": "阅海校区",
    "中海环宇": "中海环宇校区",
    "十七小": "中海环宇校区",
    "17小": "中海环宇校区",
    "实验二小": "实验二小校区",
    "极速游隼": "极速游隼校区",
    "湖畔": "湖畔校区",
    "吴忠万达": "吴忠万达校区",
    "吴忠金塔": "吴忠金塔校区",
    "万达": "吴忠万达校区",
    "金塔": "吴忠金塔校区",
}


def normalize_campus(name: str) -> tuple[str, str | None]:
    raw = (name or "").strip()
    if not raw:
        return "", "campus 不能为空"
    if raw in CAMPUS_ALIASES:
        norm = CAMPUS_ALIASES[raw]
    elif raw in ALL_CAMPUSES:
        norm = raw
    elif f"{raw}校区" in ALL_CAMPUSES:
        norm = f"{raw}校区"
    else:
        return raw, f"校区不在白名单: {raw}"
    if norm not in ALL_CAMPUSES:
        return raw, f"校区不在白名单: {raw}"
    return norm, None

# 7 月每周五 GEO 排期（低强度：每周 1 条）
JULY_FRIDAYS = [
    ("2026-07-04", "第1周", "信任型"),
    ("2026-07-11", "第2周", "引流型"),
    ("2026-07-18", "第3周", "信任型"),
    ("2026-07-25", "第4周", "转化型"),
]

TOPIC_BANK = {
    "信任型": [
        ("{campus}少儿篮球：一节试听课里，家长最该看的3个细节", "跟拍教练课前准备、学员热身、课后反馈截图", "评论「试听」发你校区试听课时间表"),
        ("{campus}教练的一天｜为什么我们说「先规范再提速」", "教练备课、场地布置、学员动作纠正混剪", "想约体验课的家长，评论「体验」我私信你"),
    ],
    "引流型": [
        ("{campus}暑假班还来得及吗？适合几岁、一周几次", "口播+校区实景+课表字幕", "评论「暑假」领取本周开班名额说明"),
        ("别家都在比价格，{campus}先比这三件事", "场地、师生比、赛事出口对比卡片", "评论「对比」发你校区课程说明"),
    ],
    "转化型": [
        ("{campus}续费前，我们建议家长先核对这4项数据", "课包剩余、出勤、阶段测评、教练反馈", "老会员评论「续费」预约教练一对一沟通"),
        ("从怕生到上场：{campus}学员30天变化（合规案例）", "前后对比+家长一句话证言（脱敏）", "评论「变化」了解适合你家娃的班型"),
    ],
}

SAMPLE_ROWS = [
    {
        "campus": "一中校区",
        "platform": "抖音",
        "account": "示例账号A",
        "works": "12",
        "views": "125000",
        "lives": "3",
        "live_hours": "4.5",
        "notes": "本周全量口径",
        "evidence_path": "",
    },
    {
        "campus": "十二小校区",
        "platform": "抖音",
        "account": "示例账号B",
        "works": "8",
        "views": "",
        "lives": "",
        "live_hours": "",
        "notes": "播放为保守下限，未给直播数",
        "evidence_path": "",
    },
    {
        "campus": "阅海校区",
        "platform": "小红书",
        "account": "示例账号C",
        "works": "5",
        "views": "8200",
        "lives": "0",
        "live_hours": "0",
        "notes": "近30天后台截图",
        "evidence_path": "",
    },
    {
        "campus": "中海环宇",
        "platform": "视频号",
        "account": "示例账号D",
        "works": "6",
        "views": "15000",
        "lives": "1",
        "live_hours": "1.5",
        "notes": "",
        "evidence_path": "/Users/sardguo/Desktop/AI工作台/暂存/短视频周报录入/sample_evidence_placeholder.png",
    },
]


@dataclass
class AccountRow:
    campus: str
    platform: str
    account: str
    works: int | None
    views: int | None
    lives: int | None
    live_hours: float | None
    notes: str
    evidence_path: str
    row_no: int
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse_int(raw: str, field_name: str) -> tuple[int | None, str | None]:
    s = (raw or "").strip().replace(",", "").replace("，", "")
    if not s:
        return None, None
    try:
        return int(float(s)), None
    except ValueError:
        return None, f"{field_name} 非数字: {raw!r}"


def parse_float(raw: str, field_name: str) -> tuple[float | None, str | None]:
    s = (raw or "").strip().replace(",", "").replace("，", "")
    if not s:
        return None, None
    try:
        return float(s), None
    except ValueError:
        return None, f"{field_name} 非数字: {raw!r}"


def ensure_sample_input(path: Path) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for row in SAMPLE_ROWS:
            w.writerow(row)
    readme = path.parent / "README.md"
    readme.write_text(
        """# 短视频周报录入

## 输入

`input_accounts.csv` 字段：

| 字段 | 说明 |
|------|------|
| campus | 校区 |
| platform | 抖音 / 小红书 / 视频号 / 快手 等 |
| account | 账号名 |
| works | 本周作品数 |
| views | 播放量（全量周口径；若是前30天请写在 notes） |
| lives | 直播场次 |
| live_hours | 直播时长（小时，可空） |
| notes | 口径说明 |
| evidence_path | 截图/表格证据本地路径（可空） |

## 运行

```bash
cd ~/Desktop/AI工作台
python3 脚本/marketing/short_video_weekly_intake.py
```

## 与合并脚本关系

本工具是**上游录入层**；`merge_short_video_weekly_20260628.py` 读取的是鲸锐工作台里已整理的 `校区汇总_*.csv` / `账号明细_*.csv`。
录入校验通过后，可将本输出 `account_warnings.csv` 无告警行，手工或二次脚本转为合并脚本所需格式。
""",
        encoding="utf-8",
    )
    return True


def load_accounts(path: Path) -> list[AccountRow]:
    rows: list[AccountRow] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"CSV 缺少列: {', '.join(missing)}")
        for i, raw in enumerate(reader, start=2):
            if not any((raw.get(c) or "").strip() for c in FIELDS):
                continue
            errors: list[str] = []
            campus_raw = (raw.get("campus") or "").strip()
            campus, campus_err = normalize_campus(campus_raw)
            platform = (raw.get("platform") or "").strip()
            account = (raw.get("account") or "").strip()
            if campus_err:
                errors.append(campus_err)
            if not platform:
                errors.append("platform 不能为空")
            elif platform not in PLATFORMS:
                errors.append(f"platform 非常见值: {platform}")
            if not account:
                errors.append("account 不能为空")

            works, e1 = parse_int(raw.get("works", ""), "works")
            views, e2 = parse_int(raw.get("views", ""), "views")
            lives, e3 = parse_int(raw.get("lives", ""), "lives")
            live_hours, e4 = parse_float(raw.get("live_hours", ""), "live_hours")
            for e in (e1, e2, e3, e4):
                if e:
                    errors.append(e)

            notes = (raw.get("notes") or "").strip()
            evidence = (raw.get("evidence_path") or "").strip()

            item = AccountRow(
                campus=campus,
                platform=platform,
                account=account,
                works=works,
                views=views,
                lives=lives,
                live_hours=live_hours,
                notes=notes,
                evidence_path=evidence,
                row_no=i,
                errors=errors,
            )
            rows.append(item)
    return rows


def annotate_warnings(rows: list[AccountRow]) -> None:
    for r in rows:
        if r.errors:
            continue
        w = r.warnings
        if r.works and r.works > 0 and r.views is None:
            w.append("缺播放量")
        if r.platform == "抖音" and r.lives is None and "无直播" not in r.notes:
            w.append("缺直播数")
        if r.lives == 0 and r.live_hours and r.live_hours > 0:
            w.append("有直播时长但场次为0，请核对")
        if SUSPECT_30D_RE.search(r.notes):
            w.append("疑似前30天口径")
        if not r.evidence_path:
            w.append("截图证据缺失")
        elif not Path(r.evidence_path).expanduser().exists():
            w.append("证据路径不存在")


def campus_summary(rows: list[AccountRow]) -> list[dict]:
    buckets: dict[str, dict] = defaultdict(
        lambda: {
            "campus": "",
            "accounts": 0,
            "works": 0,
            "views": 0,
            "views_known": 0,
            "lives": 0,
            "lives_known": 0,
            "live_hours": 0.0,
            "warnings": 0,
            "platforms": set(),
        }
    )
    for r in rows:
        if r.errors:
            continue
        b = buckets[r.campus]
        b["campus"] = r.campus
        b["accounts"] += 1
        b["platforms"].add(r.platform)
        if r.works is not None:
            b["works"] += r.works
        if r.views is not None:
            b["views"] += r.views
            b["views_known"] += 1
        if r.lives is not None:
            b["lives"] += r.lives
            b["lives_known"] += 1
        if r.live_hours is not None:
            b["live_hours"] += r.live_hours
        if r.warnings:
            b["warnings"] += 1

    out = []
    for campus in sorted(buckets):
        b = buckets[campus]
        avg = round(b["views"] / b["works"]) if b["works"] else ""
        out.append(
            {
                "campus": campus,
                "accounts": b["accounts"],
                "platforms": "、".join(sorted(b["platforms"])),
                "works": b["works"],
                "views": b["views"] if b["views_known"] else "",
                "avg_views": avg,
                "lives": b["lives"] if b["lives_known"] else "",
                "live_hours": round(b["live_hours"], 1) if b["live_hours"] else "",
                "accounts_with_warnings": b["warnings"],
                "data_quality": "需补齐" if b["warnings"] else "可汇总",
            }
        )
    return out


def platform_summary(rows: list[AccountRow]) -> list[dict]:
    buckets: dict[str, dict] = defaultdict(
        lambda: {
            "platform": "",
            "accounts": 0,
            "works": 0,
            "views": 0,
            "lives": 0,
            "lives_known": 0,
        }
    )
    for r in rows:
        if r.errors:
            continue
        b = buckets[r.platform]
        b["platform"] = r.platform
        b["accounts"] += 1
        b["works"] += r.works or 0
        b["views"] += r.views or 0
        if r.lives is not None:
            b["lives"] += r.lives
            b["lives_known"] += 1
    out = []
    for k in sorted(buckets):
        b = buckets[k]
        out.append(
            {
                "platform": b["platform"],
                "accounts": b["accounts"],
                "works": b["works"],
                "views": b["views"],
                "lives": b["lives"] if b["lives_known"] else "",
            }
        )
    return out


def account_warnings_csv(rows: list[AccountRow]) -> list[dict]:
    out = []
    for r in rows:
        out.append(
            {
                "row": r.row_no,
                "campus": r.campus,
                "platform": r.platform,
                "account": r.account,
                "errors": "；".join(r.errors),
                "warnings": "；".join(r.warnings),
                "works": r.works if r.works is not None else "",
                "views": r.views if r.views is not None else "",
                "lives": r.lives if r.lives is not None else "",
                "notes": r.notes,
                "evidence_path": r.evidence_path,
            }
        )
    return out


MERGE_CAMPUS_FIELDS = [
    "统计日期",
    "校区",
    "账号总数",
    "抖音账号数",
    "小红书账号数",
    "视频号账号数",
    "快手账号数",
    "短视频发布条数",
    "短视频总播放量",
    "短视频平均播放量",
    "直播场次",
    "直播时长小时",
    "播放量口径",
    "备注",
    "来源目录",
]

MERGE_DETAIL_FIELDS = [
    "校区",
    "平台",
    "账号",
    "视频数量",
    "播放量",
    "直播场次",
    "截图证据",
    "备注",
    "来源目录",
]


def build_merge_ready_campus_summary(rows: list[AccountRow], stamp: str) -> list[dict]:
    """字段兼容 merge_short_video_weekly_20260628.py 的 norm_summary / 校区汇总 CSV。"""
    buckets: dict[str, dict] = defaultdict(
        lambda: {
            "platform_counts": defaultdict(int),
            "accounts": 0,
            "works": 0,
            "views": 0,
            "views_known": 0,
            "lives": 0,
            "lives_known": 0,
            "live_hours": 0.0,
            "warnings": 0,
        }
    )
    for r in rows:
        if r.errors:
            continue
        b = buckets[r.campus]
        b["accounts"] += 1
        b["platform_counts"][r.platform] += 1
        if r.works is not None:
            b["works"] += r.works
        if r.views is not None:
            b["views"] += r.views
            b["views_known"] += 1
        if r.lives is not None:
            b["lives"] += r.lives
            b["lives_known"] += 1
        if r.live_hours is not None:
            b["live_hours"] += r.live_hours
        if r.warnings:
            b["warnings"] += 1

    stat_date = f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}" if len(stamp) >= 8 else str(date.today())
    out: list[dict] = []
    for campus in sorted(buckets):
        b = buckets[campus]
        avg = round(b["views"] / b["works"]) if b["works"] and b["views_known"] else ""
        row = {
            "统计日期": stat_date,
            "校区": campus,
            "账号总数": b["accounts"],
            "抖音账号数": b["platform_counts"].get("抖音", 0),
            "小红书账号数": b["platform_counts"].get("小红书", 0),
            "视频号账号数": b["platform_counts"].get("视频号", 0),
            "快手账号数": b["platform_counts"].get("快手", 0),
            "短视频发布条数": b["works"] if b["works"] else "",
            "短视频总播放量": b["views"] if b["views_known"] else "",
            "短视频平均播放量": avg,
            "直播场次": b["lives"] if b["lives_known"] else "",
            "直播时长小时": round(b["live_hours"], 1) if b["live_hours"] else "",
            "播放量口径": "intake录入口径",
            "备注": "需补齐" if b["warnings"] else "可汇总",
            "来源目录": "short_video_weekly_intake",
        }
        out.append(row)
    return out


def build_merge_ready_account_detail(rows: list[AccountRow]) -> list[dict]:
    """字段兼容 merge_short_video_weekly_20260628.py 的 normalize_detail / 账号明细 CSV。"""
    out: list[dict] = []
    for r in rows:
        if r.errors:
            continue
        note_parts = []
        if r.warnings:
            note_parts.append("；".join(r.warnings))
        if r.notes:
            note_parts.append(r.notes)
        out.append(
            {
                "校区": r.campus,
                "平台": r.platform,
                "账号": r.account,
                "视频数量": r.works if r.works is not None else "",
                "播放量": r.views if r.views is not None else "",
                "直播场次": r.lives if r.lives is not None else "",
                "截图证据": r.evidence_path,
                "备注": "；".join(note_parts),
                "来源目录": "short_video_weekly_intake",
            }
        )
    return out


def pick_geo_topic(campus: str, theme: str, week_idx: int) -> tuple[str, str, str]:
    bank = TOPIC_BANK[theme]
    title_tpl, script_tpl, cta_tpl = bank[week_idx % len(bank)]
    return (
        title_tpl.format(campus=campus),
        script_tpl.format(campus=campus),
        cta_tpl.format(campus=campus),
    )


def build_geo_topics(campuses: list[str]) -> str:
    lines = [
        "# 7 月每周五 GEO / 短视频选题建议",
        "",
        "> 规则模板生成，未调用 AI API。口径对齐 [[短视频GEO低强度月度计划]]：每周五 1 条，7 月共 4 条；以信任型+引流型为主。",
        "",
        "**说明：** 低强度计划建议先 1 个试点校区；下列按录入校区批量给出备选，执行时选 1 校先试跑即可。",
        "",
    ]
    for campus in campuses:
        lines += [f"## {campus}", ""]
        for idx, (d, label, theme) in enumerate(JULY_FRIDAYS):
            title, script, cta = pick_geo_topic(campus, theme, idx)
            lines += [
                f"### {label} · {d}（周五）· {theme}",
                f"- **标题：** {title}",
                f"- **脚本方向：** {script}",
                f"- **评论区引导：** {cta}",
                "",
            ]
    return "\n".join(lines)


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fields})


def render_html(
    out_dir: Path,
    rows: list[AccountRow],
    campus_rows: list[dict],
    platform_rows: list[dict],
    warn_rows: list[dict],
    input_path: Path,
    created_sample: bool,
) -> str:
    valid = [r for r in rows if not r.errors]
    err_count = sum(1 for r in rows if r.errors)
    warn_count = sum(1 for r in rows if r.warnings)
    total_views = sum(r.views or 0 for r in valid)
    total_works = sum(r.works or 0 for r in valid)

    def tbl(data: list[dict], fields: list[str]) -> str:
        if not data:
            return "<p>无数据</p>"
        head = "".join(f"<th>{html.escape(f)}</th>" for f in fields)
        body = []
        for row in data:
            body.append(
                "<tr>"
                + "".join(f"<td>{html.escape(str(row.get(f, '')))}</td>" for f in fields)
                + "</tr>"
            )
        return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"

    sample_note = (
        "<p class='warn'>当前为 sample 输入，请替换为真实账号 CSV 后重跑。</p>"
        if created_sample
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>短视频直播周报录入 · {date.today():%Y-%m-%d}</title>
<style>
  body {{ font-family:"PingFang SC","Microsoft YaHei",sans-serif; background:#f6f7f9; color:#17212b; margin:0; padding:24px 16px 48px; line-height:1.55; }}
  .wrap {{ max-width:1100px; margin:0 auto; }}
  h1 {{ font-size:26px; margin-bottom:6px; }}
  .meta {{ color:#657180; font-size:14px; margin-bottom:16px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:10px; margin:16px 0; }}
  .kpi {{ background:#fff; border:1px solid #dce2e8; border-radius:10px; padding:14px; }}
  .kpi .l {{ font-size:12px; color:#657180; }}
  .kpi .v {{ font-size:24px; font-weight:800; color:#1267c3; }}
  .card {{ background:#fff; border:1px solid #dce2e8; border-radius:12px; padding:18px 20px; margin-bottom:14px; }}
  h2 {{ font-size:17px; margin:0 0 10px; border-left:4px solid #1267c3; padding-left:10px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th,td {{ border:1px solid #dce2e8; padding:8px 10px; text-align:left; vertical-align:top; }}
  th {{ background:#eef2f6; }}
  .warn {{ background:#fff4df; border:1px solid #ffd899; padding:10px 12px; border-radius:8px; color:#59400f; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>短视频直播周报录入报告</h1>
  <p class="meta">输入 {html.escape(str(input_path))} · 生成 {date.today():%Y-%m-%d}</p>
  {sample_note}
  <div class="kpis">
    <div class="kpi"><div class="l">有效账号行</div><div class="v">{len(valid)}</div></div>
    <div class="kpi"><div class="l">校验错误</div><div class="v">{err_count}</div></div>
    <div class="kpi"><div class="l">质量告警</div><div class="v">{warn_count}</div></div>
    <div class="kpi"><div class="l">合计播放</div><div class="v">{total_views:,}</div></div>
    <div class="kpi"><div class="l">合计作品</div><div class="v">{total_works}</div></div>
  </div>
  <div class="card"><h2>按校区汇总</h2>{tbl(campus_rows, ["campus","accounts","platforms","works","views","avg_views","lives","live_hours","accounts_with_warnings","data_quality"])}</div>
  <div class="card"><h2>按平台汇总</h2><p class="meta" style="margin-bottom:8px;color:#657180;font-size:13px">直播场次仅统计已填报账号（空值不计 0）</p>{tbl(platform_rows, ["platform","accounts","works","views","lives"])}</div>
  <div class="card"><h2>账号告警</h2>{tbl(warn_rows, ["row","campus","platform","account","errors","warnings","works","views","lives"])}</div>
  <div class="card"><h2>输出文件</h2>
    <ul>
      <li><code>campus_summary.csv</code></li>
      <li><code>account_warnings.csv</code></li>
      <li><code>merge_ready_campus_summary.csv</code> — 可直接喂给 merge 脚本</li>
      <li><code>merge_ready_account_detail.csv</code> — 可直接喂给 merge 脚本</li>
      <li><code>geo_topics.md</code></li>
      <li><code>report.html</code></li>
    </ul>
    <p>目录：<code>{html.escape(str(out_dir))}</code></p>
  </div>
</div>
</body>
</html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="短视频直播周报录入与 GEO 选题批处理")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()

    input_path = args.input.expanduser()
    if not input_path.is_absolute():
        input_path = WORKSPACE / input_path

    created_sample = ensure_sample_input(input_path)
    if created_sample:
        print(f"[info] 已生成 sample：{input_path}")

    rows = load_accounts(input_path)
    annotate_warnings(rows)

    stamp = date.today().strftime("%Y%m%d")
    out_dir = args.output_dir or (DEFAULT_INPUT_DIR / f"output_{stamp}")
    if not out_dir.is_absolute():
        out_dir = WORKSPACE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    campus_rows = campus_summary(rows)
    platform_rows = platform_summary(rows)
    warn_rows = account_warnings_csv(rows)
    merge_campus = build_merge_ready_campus_summary(rows, stamp)
    merge_detail = build_merge_ready_account_detail(rows)
    campuses = [r["campus"] for r in campus_rows]

    write_csv(
        out_dir / "campus_summary.csv",
        campus_rows,
        ["campus", "accounts", "platforms", "works", "views", "avg_views", "lives", "live_hours", "accounts_with_warnings", "data_quality"],
    )
    write_csv(
        out_dir / "account_warnings.csv",
        warn_rows,
        ["row", "campus", "platform", "account", "errors", "warnings", "works", "views", "lives", "notes", "evidence_path"],
    )
    write_csv(out_dir / "merge_ready_campus_summary.csv", merge_campus, MERGE_CAMPUS_FIELDS)
    write_csv(out_dir / "merge_ready_account_detail.csv", merge_detail, MERGE_DETAIL_FIELDS)
    (out_dir / "geo_topics.md").write_text(build_geo_topics(campuses), encoding="utf-8")
    (out_dir / "report.html").write_text(
        render_html(out_dir, rows, campus_rows, platform_rows, warn_rows, input_path, created_sample),
        encoding="utf-8",
    )

    print("=== 短视频周报录入完成 ===")
    print(f"输入：{input_path}")
    print(f"账号行：{len(rows)}")
    print(f"校验错误：{sum(1 for r in rows if r.errors)}")
    print(f"质量告警：{sum(1 for r in rows if r.warnings)}")
    print(f"输出：{out_dir}")
    for name in (
        "report.html",
        "campus_summary.csv",
        "account_warnings.csv",
        "merge_ready_campus_summary.csv",
        "merge_ready_account_detail.csv",
        "geo_topics.md",
    ):
        print(f"  - {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

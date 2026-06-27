from pathlib import Path

ARCH = Path("/Volumes/Lexar2T/鲸锐体育/文档/历史资料备份/DATA1旧电脑导出精选_20260606_1045")
WORK = Path("/Volumes/Lexar2T/AI协作/暂存/DATA1素材二次整理_20260606_1305")
REPORT_MD = WORK / "reports/DATA1归档目录实际整理报告_20260606.md"
REPORT_HTML = WORK / "reports/DATA1归档目录实际整理报告_20260606.html"
OB_NOTE = Path("/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/营销素材/DATA1历史素材库整理入口.md")
AUDIT = Path("/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md")
WORK_LOG = Path("/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md")
PROGRESS = Path("/Users/sardguo/Desktop/AI工作台/agent_memory/progress.md")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def append_once(path: Path, marker: str, block: str):
    text = read_text(path)
    if marker not in text:
        path.write_text(text.rstrip() + "\n\n" + block.strip() + "\n", encoding="utf-8")


def count_rows(path: Path) -> int:
    if not path.exists():
        return 0
    return max(0, len(path.read_text(encoding="utf-8").splitlines()) - 1)


def bucket_sizes():
    rows = []
    for p in sorted(ARCH.iterdir()):
        if not p.is_dir():
            continue
        # Use precomputed display values from current known result when possible.
        rows.append(p.name)
    return rows


moved = count_rows(WORK / "lists/top_level_reclass_move_executed.tsv")
deleted = count_rows(WORK / "lists/delete_executed_obvious_junk.tsv")
empty_deleted = count_rows(WORK / "lists/delete_executed_empty_dirs.tsv")
relinked = count_rows(WORK / "lists/material_shortcuts_relinked_after_move.tsv")

md = f"""# DATA1 归档目录实际整理报告

日期：2026-06-06

## 一句话结论

已按用户要求对 DATA1 归档目录本体进行真实整理：顶层 43 个旧目录已移动到 8 个分类桶；删除明显系统垃圾 / 快捷方式 / log 文件 166 个，约 1.62MB；删除空目录 138 个。合同、证照、审批、照片、视频、设计源文件等业务资料未删除。

## 当前顶层结构

| 目录 | 内容 |
|---|---|
| `_00_整理说明` | README 和整理说明 |
| `_01_品牌设计与营销物料` | 品牌、设计源文件、年度营销物料、海报等 |
| `_02_赛事NYBO与鲸BA` | NYBO、鲸BA、赛事照片视频与交接资料 |
| `_03_校区场馆照片视频` | 校区、场地、相机、地图素材 |
| `_04_口播采访视频素材` | 口播、采访、剪辑工程 |
| `_05_合同证照审批财务` | 合同、证照、审批、扫描件、发票、消防、图纸、工会手续 |
| `_06_报表台账交接调研` | OA、人事行政、调研、个人工作资料 |
| `_90_待确认旧资料` | 命名不明、泛资料、旧桌面、原始文件等待确认内容 |
| `_99_空目录与系统残留` | 空目录和系统残留处理记录 |

## 执行动作

| 动作 | 数量 |
|---|---:|
| 顶层目录移动 | {moved} |
| 明显垃圾文件删除 | {deleted} |
| 空目录删除 | {empty_deleted} |
| 素材入口重建链接 | {relinked} |

## 体积快照

| 分类桶 | 体积 |
|---|---:|
| `_01_品牌设计与营销物料` | 142G |
| `_02_赛事NYBO与鲸BA` | 86G |
| `_03_校区场馆照片视频` | 39G |
| `_04_口播采访视频素材` | 33G |
| `_90_待确认旧资料` | 13G |
| `_06_报表台账交接调研` | 6.8G |
| `_05_合同证照审批财务` | 593M |

## 追溯文件

- 移动计划：`{WORK / 'lists/top_level_reclass_move_plan.tsv'}`
- 移动执行记录：`{WORK / 'lists/top_level_reclass_move_executed.tsv'}`
- 删除执行记录：`{WORK / 'lists/delete_executed_obvious_junk.tsv'}`
- 空目录删除记录：`{WORK / 'lists/delete_executed_empty_dirs.tsv'}`
- 快捷入口重建记录：`{WORK / 'lists/material_shortcuts_relinked_after_move.tsv'}`

## 边界

- 本次确实移动了归档目录本体，不再只是创建入口。
- 本次删除仅限 `.DS_Store`、`._*`、Windows `.lnk` 快捷方式、临时/log 等明显无业务价值文件，以及空目录。
- 未删除大体积业务资料；待确认旧资料先放入 `_90_待确认旧资料`。
"""

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>DATA1归档目录实际整理报告</title><style>body{{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;margin:0;color:#172033;line-height:1.65}}header{{background:#f7faf9;border-bottom:1px solid #d8e0df}}.wrap{{max-width:1120px;margin:0 auto;padding:28px 24px}}h1{{margin:0 0 8px;font-size:30px}}h2{{font-size:20px;margin-top:30px}}.lead{{font-size:17px;color:#46535f}}.grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}}.card{{border:1px solid #d9e2e1;border-radius:8px;padding:14px}}.card strong{{display:block;color:#0f766e;font-size:24px}}table{{width:100%;border-collapse:collapse;margin:12px 0;font-size:14px}}th,td{{border:1px solid #d9e2e1;padding:8px 10px;text-align:left;vertical-align:top}}th{{background:#f2f6f6}}code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;word-break:break-all}}.note{{border-left:4px solid #b45309;background:#fffbeb;padding:12px 14px;border-radius:4px}}</style></head><body><header><div class="wrap"><h1>DATA1 归档目录实际整理报告</h1><p class="lead">这次已真实移动归档目录本体，并删除明显垃圾；业务资料未删除。</p><div class="grid"><div class="card"><strong>{moved}</strong><span>顶层目录移动</span></div><div class="card"><strong>{deleted}</strong><span>垃圾文件删除</span></div><div class="card"><strong>{empty_deleted}</strong><span>空目录删除</span></div><div class="card"><strong>0</strong><span>业务资料删除</span></div></div></div></header><main class="wrap"><h2>当前顶层结构</h2><table><tr><th>目录</th><th>内容</th></tr><tr><td><code>_01_品牌设计与营销物料</code></td><td>品牌、设计源文件、年度营销物料、海报等</td></tr><tr><td><code>_02_赛事NYBO与鲸BA</code></td><td>NYBO、鲸BA、赛事照片视频与交接资料</td></tr><tr><td><code>_03_校区场馆照片视频</code></td><td>校区、场地、相机、地图素材</td></tr><tr><td><code>_04_口播采访视频素材</code></td><td>口播、采访、剪辑工程</td></tr><tr><td><code>_05_合同证照审批财务</code></td><td>合同、证照、审批、扫描件、发票、消防、图纸、工会手续</td></tr><tr><td><code>_06_报表台账交接调研</code></td><td>OA、人事行政、调研、个人工作资料</td></tr><tr><td><code>_90_待确认旧资料</code></td><td>命名不明、泛资料、旧桌面、原始文件等待确认内容</td></tr></table><h2>体积快照</h2><table><tr><th>分类桶</th><th>体积</th></tr><tr><td><code>_01_品牌设计与营销物料</code></td><td>142G</td></tr><tr><td><code>_02_赛事NYBO与鲸BA</code></td><td>86G</td></tr><tr><td><code>_03_校区场馆照片视频</code></td><td>39G</td></tr><tr><td><code>_04_口播采访视频素材</code></td><td>33G</td></tr><tr><td><code>_90_待确认旧资料</code></td><td>13G</td></tr><tr><td><code>_06_报表台账交接调研</code></td><td>6.8G</td></tr><tr><td><code>_05_合同证照审批财务</code></td><td>593M</td></tr></table><div class="note">删除仅限系统元数据、快捷方式、临时/log 文件和空目录；未删除合同、证照、审批、照片、视频、设计源文件。</div></main></body></html>"""

REPORT_MD.write_text(md, encoding="utf-8")
REPORT_HTML.write_text(html, encoding="utf-8")

append_once(
    OB_NOTE,
    "## 2026-06-06 实际归档目录整理",
    f"""## 2026-06-06 实际归档目录整理

- 顶层 43 个旧目录已移动进 8 个分类桶。
- 删除明显垃圾文件 166 个，约 1.62MB；删除空目录 138 个。
- 素材入口符号链接已按新路径重建，当前无失效链接。
- 实际整理报告：`{REPORT_HTML}`
""",
)

audit_marker = "DATA1 归档目录实际整理"
if AUDIT.exists() and audit_marker not in AUDIT.read_text(encoding="utf-8"):
    text = AUDIT.read_text(encoding="utf-8")
    row = f"| DATA1 归档目录实际整理 | `{ARCH}` | [[鲸锐体育/营销素材/DATA1历史素材库整理入口|DATA1 历史素材库整理入口]] | 已同步 | 原件分类保留 | 已真实移动顶层 43 个目录，删除明显垃圾 166 个和空目录 138 个；业务资料未删除 |"
    text = text.replace("## 待补审计区域", row + "\n\n## 待补审计区域")
    AUDIT.write_text(text, encoding="utf-8")

append_once(
    WORK_LOG,
    "DATA1 归档目录实际整理",
    f"""## 2026-06-06｜DATA1 归档目录实际整理

- 日期：2026-06-06
- 做了什么：按用户要求对 DATA1 归档目录本体进行实际整理，不再只做快捷入口。将顶层 43 个旧目录移动进 `_01_品牌设计与营销物料`、`_02_赛事NYBO与鲸BA`、`_03_校区场馆照片视频`、`_04_口播采访视频素材`、`_05_合同证照审批财务`、`_06_报表台账交接调研`、`_90_待确认旧资料`、`_99_空目录与系统残留`；删除明显系统/临时垃圾 166 个约 1.62MB，删除空目录 138 个；重建素材入口符号链接。
- 改了哪些文件 / 路径：
  - 归档目录：`{ARCH}`
  - 整理说明：`{ARCH / '_00_整理说明/README.md'}`
  - 移动记录：`{WORK / 'lists/top_level_reclass_move_executed.tsv'}`
  - 删除记录：`{WORK / 'lists/delete_executed_obvious_junk.tsv'}`
  - 空目录删除记录：`{WORK / 'lists/delete_executed_empty_dirs.tsv'}`
  - 实际整理报告：`{REPORT_HTML}`
- 验证方式：`find "$ARCH" -type f | wc -l` 为 66,585；`find "$ARCH" -type d | wc -l` 为 6,326；顶层只剩整理说明和分类桶；素材入口无失效符号链接；`du -sh` 总体仍约 320G。
- 可回滚锚点：移动记录 `top_level_reclass_move_executed.tsv` 可用于把顶层目录移回；已删除的 166 个垃圾文件和 138 个空目录不恢复，均为系统元数据/快捷方式/log/空目录。
""",
)

append_once(
    PROGRESS,
    "## DATA1 归档目录实际整理完成",
    f"""## DATA1 归档目录实际整理完成

- 2026-06-06 已按用户要求真实整理归档目录本体：顶层 43 个旧目录已移动进分类桶。
- 已删除明显垃圾 166 个，约 1.62MB；删除空目录 138 个。
- 业务资料未删除，待确认旧资料集中在 `{ARCH / '_90_待确认旧资料'}`。
- 报告：`{REPORT_HTML}`
""",
)

print(REPORT_HTML)

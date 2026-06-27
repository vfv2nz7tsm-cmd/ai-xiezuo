from pathlib import Path
from datetime import datetime

WORK = Path("/Volumes/Lexar2T/AI协作/暂存/DATA1素材二次整理_20260606_1305")
MATERIAL = Path("/Volumes/Lexar2T/鲸锐体育/营销/历史素材库_DATA1_整理中")
ARCH = Path("/Volumes/Lexar2T/鲸锐体育/文档/历史资料备份/DATA1旧电脑导出精选_20260606_1045")
OB_NOTE = Path("/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/营销素材/DATA1历史素材库整理入口.md")
OB_INDEX = Path("/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/业务记忆总索引.md")
AUDIT = Path("/Volumes/Lexar2T/AI协作/Obsidian知识库/鲸锐体育/文件清理审计表.md")
WORK_LOG = Path("/Volumes/Lexar2T/AI协作/记忆备份/codex-memory-2026-05-23/work_log.md")


def read_tsv(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rows.append(line.split("\t"))
    return rows


def ensure_contains(path: Path, marker: str, block: str):
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if marker not in text:
        text = text.rstrip() + "\n\n" + block.strip() + "\n"
        path.write_text(text, encoding="utf-8")


summary_rows = read_tsv(WORK / "lists/category_summary.tsv")
cleanup_rows = read_tsv(WORK / "lists/cleanup_summary.tsv")
link_count = sum(1 for p in MATERIAL.glob("*/*/*") if p.is_symlink()) + sum(
    1 for p in MATERIAL.glob("*/*") if p.is_symlink()
)

summary_table = "\n".join(
    f"| {r[0]} | {r[1]} | {r[2]}G |"
    for r in summary_rows
    if len(r) >= 3 and r[0] != "category"
)

cleanup_map = {}
for r in cleanup_rows:
    if not r:
        continue
    cleanup_map[r[0]] = r[1:]

safe_files = cleanup_map.get("safe_cleanup_files", ["0", "size_mb", "0"])
zero_files = cleanup_map.get("zero_byte_files", ["0"])
unrelated = cleanup_map.get("unrelated_review_files", ["0", "size_gb", "0"])
high_value = cleanup_map.get("high_value_keep_files", ["0", "size_gb", "0"])

md = f"""# DATA1 素材二次整理报告

日期：2026-06-06

## 一句话结论

DATA1 归档素材已完成第二层可用化整理：在 Lexar2T 营销目录下建立 8 大类、细分场景、共 {link_count} 个快捷入口；生成高价值保留索引、重复审计清单、明显垃圾候选、空文件候选和无关旧参考候选。历史备份原件未移动、未删除。

## 关键路径

| 类型 | 路径 |
|---|---|
| 素材入口 | `{MATERIAL}` |
| 原始归档 | `{ARCH}` |
| 二次整理工作区 | `{WORK}` |
| 分类索引 | `{WORK / 'lists/material_file_classification.tsv'}` |
| HTML 看板 | `{WORK / 'reports/DATA1素材二次整理报告_20260606.html'}` |

## 分类摘要

| 分类 | 文件数 | 体积 |
|---|---:|---:|
{summary_table}

## 清理与保留判断

| 类型 | 数量 / 体积 | 处理建议 |
|---|---:|---|
| 高价值保留索引 | {high_value[0]} 个，约 {high_value[-1]}G | 保留，优先用于后续找素材 |
| 明显垃圾候选 | {safe_files[0]} 个，约 {safe_files[-1]}MB | 可作为后续“拟删除清单”基础，但本次未删 |
| 空文件候选 | {zero_files[0]} 个 | 可复核后清理 |
| 无关旧参考候选 | {unrelated[0]} 个，约 {unrelated[-1]}G | 多为旧人力/地产参考和泛资料，建议人工确认后再移入隔离归档或删除 |
| 同名同大小重复候选 | 3,670 组 | 仅作为审计线索，不自动删 |
| 同名重复复核候选 | 4,908 组 | 仅作为审计线索，不自动删 |

## 已建立的细分入口

- 品牌与设计源文件：Logo 与 VI、品牌手册与品质标准、门头与场馆包装、AI/PSD/PSB 源文件。
- 营销活动与海报：开业招生、开学季寒暑假、价格表与转介绍、节假日通知、招聘与团队。
- 赛事 NYBO 与鲸BA：NYBO 赛区文件、鲸BA 视频与照片、赛事包装制作物、比赛照片与回传。
- 校区场馆照片视频：校区照片、场馆卖点视频、场地调研照片、相机原始素材。
- 口播采访视频素材：口播素材、采访原片、采访剪辑工程、视频框与公众号长图。
- 合同证照审批资料：合同协议、证照与办证、消防与图纸、工会与发票。
- 报表台账与交接资料：OA 周报月报、nico 交接、市场调研与开发、财务台账。
- 待确认与重复候选：明显垃圾候选、无关旧资料候选、空文件候选、重复审计清单。

## 重要边界

- 本次没有删除任何历史备份文件。
- 本次没有复制第二份 320G 素材，入口主要是符号链接。
- 合同、证照、审批、校区资料即使同名同大小，也可能有路径语境，不能自动删。
- 如果后续要释放空间，应先从 `safe_cleanup_candidates.tsv` 和 `zero_byte_candidates.tsv` 生成“拟删除清单”，再确认执行。
"""

html_rows = "\n".join(
    f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}G</td></tr>"
    for r in summary_rows
    if len(r) >= 3 and r[0] != "category"
)

html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>DATA1素材二次整理报告</title>
  <style>
    body{{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;margin:0;color:#172033;background:#fff;line-height:1.65}}
    header{{background:#f7faf9;border-bottom:1px solid #d8e0df}}
    .wrap{{max-width:1120px;margin:0 auto;padding:28px 24px}}
    h1{{margin:0 0 8px;font-size:30px}} h2{{margin-top:30px;font-size:20px}}
    .lead{{font-size:17px;color:#46535f}} .grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}}
    .card{{border:1px solid #d9e2e1;border-radius:8px;padding:14px;background:#fff}} .card strong{{display:block;font-size:24px;color:#0f766e}}
    table{{width:100%;border-collapse:collapse;margin:12px 0;font-size:14px}} th,td{{border:1px solid #d9e2e1;padding:8px 10px;text-align:left;vertical-align:top}} th{{background:#f2f6f6}}
    code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;word-break:break-all}}
    .note{{border-left:4px solid #b45309;background:#fffbeb;padding:12px 14px;border-radius:4px}}
  </style>
</head>
<body>
<header><div class="wrap">
  <h1>DATA1 素材二次整理报告</h1>
  <p class="lead">已建立 8 大类、细分场景、{link_count} 个快捷入口；历史备份原件未移动、未删除。</p>
  <div class="grid">
    <div class="card"><strong>{link_count}</strong><span>快捷入口</span></div>
    <div class="card"><strong>{high_value[-1]}G</strong><span>高价值保留索引</span></div>
    <div class="card"><strong>{safe_files[0]}</strong><span>明显垃圾候选</span></div>
    <div class="card"><strong>0</strong><span>本次删除文件</span></div>
  </div>
</div></header>
<main class="wrap">
  <h2>关键路径</h2>
  <table><tr><th>类型</th><th>路径</th></tr>
    <tr><td>素材入口</td><td><code>{MATERIAL}</code></td></tr>
    <tr><td>原始归档</td><td><code>{ARCH}</code></td></tr>
    <tr><td>二次整理工作区</td><td><code>{WORK}</code></td></tr>
  </table>
  <h2>分类摘要</h2>
  <table><tr><th>分类</th><th>文件数</th><th>体积</th></tr>{html_rows}</table>
  <h2>清理与保留判断</h2>
  <table><tr><th>类型</th><th>数量 / 体积</th><th>处理建议</th></tr>
    <tr><td>高价值保留索引</td><td>{high_value[0]} 个，约 {high_value[-1]}G</td><td>保留，优先用于后续找素材</td></tr>
    <tr><td>明显垃圾候选</td><td>{safe_files[0]} 个，约 {safe_files[-1]}MB</td><td>可作为后续拟删除清单基础，本次未删</td></tr>
    <tr><td>空文件候选</td><td>{zero_files[0]} 个</td><td>可复核后清理</td></tr>
    <tr><td>无关旧参考候选</td><td>{unrelated[0]} 个，约 {unrelated[-1]}G</td><td>建议人工确认后再隔离或删除</td></tr>
  </table>
  <div class="note">重复候选不等于可删除。合同、证照、审批、校区资料即便同名同大小，也可能因为所在路径不同而有凭证语境。</div>
</main>
</body>
</html>
"""

(WORK / "reports").mkdir(parents=True, exist_ok=True)
(WORK / "reports/DATA1素材二次整理报告_20260606.md").write_text(md, encoding="utf-8")
(WORK / "reports/DATA1素材二次整理报告_20260606.html").write_text(html, encoding="utf-8")

readme = MATERIAL / "README.md"
ensure_contains(
    readme,
    "## 第二层整理结果",
    f"""
## 第二层整理结果

- 已细分为 8 大类、多场景入口，共 {link_count} 个快捷入口。
- 高价值保留索引：{high_value[0]} 个，约 {high_value[-1]}G。
- 明显垃圾候选：{safe_files[0]} 个，约 {safe_files[-1]}MB，本次未删除。
- 空文件候选：{zero_files[0]} 个，本次未删除。
- 无关旧参考候选：{unrelated[0]} 个，约 {unrelated[-1]}G，需要人工确认。
- 二次整理报告：`{WORK / 'reports/DATA1素材二次整理报告_20260606.html'}`
""",
)

ob_block = f"""
## 2026-06-06 第二层整理补充

- 素材入口已扩展到 {link_count} 个快捷入口。
- 高价值保留索引：{high_value[0]} 个，约 {high_value[-1]}G。
- 明显垃圾候选：{safe_files[0]} 个，约 {safe_files[-1]}MB；空文件候选：{zero_files[0]} 个；本次均未删除。
- 无关旧参考候选：{unrelated[0]} 个，约 {unrelated[-1]}G，主要作为后续人工确认范围。
- 二次整理报告：`{WORK / 'reports/DATA1素材二次整理报告_20260606.html'}`
"""
ensure_contains(OB_NOTE, "## 2026-06-06 第二层整理补充", ob_block)

audit_marker = "DATA1 素材二次整理报告"
audit_row = f"| DATA1 素材二次整理报告 | `{ARCH}`、`{MATERIAL}`、`{WORK}` | [[鲸锐体育/营销素材/DATA1历史素材库整理入口|DATA1 历史素材库整理入口]] | 已同步 | 原件必须保留 | 第二层整理扩展到 {link_count} 个快捷入口；生成高价值保留、明显垃圾、空文件、无关旧参考和重复审计清单；未删除原件 |"
if AUDIT.exists():
    text = AUDIT.read_text(encoding="utf-8")
    if audit_marker not in text:
        text = text.replace(
            "## 待补审计区域",
            audit_row + "\n\n## 待补审计区域",
        )
        AUDIT.write_text(text, encoding="utf-8")

log_marker = "DATA1 素材二次整理报告与清理候选"
log_block = f"""

## 2026-06-06｜DATA1 素材二次整理报告与清理候选

- 日期：2026-06-06
- 做了什么：继续整理 Lexar2T 上的 DATA1 历史素材库，将素材入口细分到 8 大类多场景，共 {link_count} 个符号链接入口；生成高价值保留索引、明显垃圾候选、空文件候选、无关旧参考候选和二次整理 HTML 报告。全程未删除历史备份原件。
- 改了哪些文件 / 路径：
  - 素材入口：`{MATERIAL}`
  - 二次整理报告：`{WORK / 'reports/DATA1素材二次整理报告_20260606.html'}`
  - Markdown 报告：`{WORK / 'reports/DATA1素材二次整理报告_20260606.md'}`
  - 清理候选：`{WORK / 'lists/safe_cleanup_candidates.tsv'}`、`{WORK / 'lists/zero_byte_candidates.tsv'}`、`{WORK / 'lists/unrelated_old_reference_candidates.tsv'}`
  - 高价值索引：`{WORK / 'lists/high_value_keep_index.tsv'}`
  - Obsidian 摘要：`{OB_NOTE}`
- 验证方式：统计素材入口符号链接 {link_count} 个；`cleanup_summary.tsv` 显示高价值保留 {high_value[0]} 个/约 {high_value[-1]}G，明显垃圾候选 {safe_files[0]} 个/约 {safe_files[-1]}MB，空文件候选 {zero_files[0]} 个，无关旧参考候选 {unrelated[0]} 个/约 {unrelated[-1]}G；HTML 报告已生成。
- 可回滚锚点：删除二次整理报告、清理候选清单和新增符号链接入口即可回退；历史备份原件未移动、未删除。
"""
ensure_contains(WORK_LOG, log_marker, log_block)

print(WORK / "reports/DATA1素材二次整理报告_20260606.html")

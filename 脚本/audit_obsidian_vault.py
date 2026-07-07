#!/usr/bin/env python3
"""Obsidian 知识库巡检：孤立笔记、frontmatter/标题规范、成品路径断链。只读，不改原文。"""
from __future__ import annotations

import argparse
import csv
import html
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
VAULT = WORKSPACE / "Obsidian知识库"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
MD_LINK_RE = re.compile(r"\]\(([^)]+\.md)\)")
H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.M)

HOME_EXPAND = {
    "~/Desktop/AI工作台": "/Users/sardguo/Desktop/AI工作台",
    "~/Desktop/鲸锐工作台": "/Users/sardguo/Desktop/鲸锐工作台",
}

ABS_PATH_RE = re.compile(
    r"(?:"
    r"/Users/sardguo/Desktop/(?:AI工作台|鲸锐工作台)(?:/[^\s\]`\"'<>|，。；、）\]]+)+"
    r"|~/Desktop/(?:AI工作台|鲸锐工作台)(?:/[^\s\]`\"'<>|，。；、）\]]+)+"
    r")"
)

# 文件名禁止日期后缀（规约）
BAD_FILENAME_RE = re.compile(
    r"(?:"
    r"[-_]\d{8}"  # _20260630
    r"|[-_]20\d{6}(?=\.md$)"  # _20260630 full
    r"|-20\d{2}-\d{2}上线"
    r"|-\d{8}$"
    r")",
    re.I,
)

INDEX_NAME_HINTS = ("索引", "首页", "业务记忆总索引", "文件清理审计表", "资料确认工作台")


@dataclass
class Finding:
    category: str
    severity: str
    note: str
    line: int
    detail: str
    snippet: str


def parse_frontmatter(text: str) -> dict[str, str]:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


def extract_h1(text: str) -> str:
    body = FRONTMATTER_RE.sub("", text, count=1) if text.startswith("---") else text
    m = H1_RE.search(body)
    return m.group(1).strip() if m else ""


def normalize_path(raw: str) -> str:
    p = raw.rstrip(".,;:)」』\"'`")
    for k, v in HOME_EXPAND.items():
        if p.startswith(k):
            p = v + p[len(k) :]
    return p


def path_exists(p: str) -> bool:
    if any(ch in p for ch in "*?{}"):
        return True
    path = Path(p)
    if path.exists():
        return True
    if path.suffix == "":
        for ext in (".html", ".md", ".xlsx", ".pdf", ".csv", ".json"):
            if path.with_suffix(ext).exists():
                return True
    return False


def is_index_file(path: Path) -> bool:
    name = path.name
    if name == "首页.md":
        return True
    return any(h in name for h in INDEX_NAME_HINTS)


def discover_index_files() -> list[Path]:
    files = [VAULT / "首页.md"]
    for p in VAULT.rglob("*.md"):
        if p.name.startswith("."):
            continue
        if is_index_file(p) and p not in files:
            files.append(p)
    return sorted(set(files))


def build_vault_maps() -> tuple[list[Path], dict[str, Path], dict[str, list[Path]]]:
    all_notes: list[Path] = []
    rel_map: dict[str, Path] = {}
    stem_map: dict[str, list[Path]] = {}
    for p in sorted(VAULT.rglob("*.md")):
        if ".obsidian" in p.parts:
            continue
        all_notes.append(p)
        rel = p.relative_to(VAULT).as_posix()
        stem = p.stem
        rel_map[rel] = p
        rel_map[rel[:-3]] = p
        rel_map[stem] = p
        stem_map.setdefault(stem, []).append(p)
    return all_notes, rel_map, stem_map


def resolve_wiki(target: str, rel_map: dict[str, Path], stem_map: dict[str, list[Path]]) -> Path | None:
    target = target.strip().replace("\\", "/")
    if not target or target.startswith("http"):
        return None
    candidates = [
        target,
        f"{target}.md",
        target.removeprefix("Obsidian知识库/"),
        f"{target.removeprefix('Obsidian知识库/')}.md",
    ]
    for c in candidates:
        if c in rel_map:
            return rel_map[c]
    stem = Path(target).stem
    hits = stem_map.get(stem, [])
    if len(hits) == 1:
        return hits[0]
    # 鲸锐体育/xxx 短链
    for p in hits:
        if target in p.as_posix() or p.stem == stem:
            return p
    return hits[0] if len(hits) == 1 else None


def collect_indexed_notes(index_files: list[Path], rel_map: dict[str, Path], stem_map: dict[str, list[Path]]) -> set[str]:
    indexed: set[str] = set()
    for idx in index_files:
        indexed.add(idx.relative_to(VAULT).as_posix())
        try:
            text = idx.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in WIKI_LINK_RE.finditer(text):
            hit = resolve_wiki(m.group(1), rel_map, stem_map)
            if hit:
                indexed.add(hit.relative_to(VAULT).as_posix())
        for m in MD_LINK_RE.finditer(text):
            hit = resolve_wiki(m.group(1), rel_map, stem_map)
            if hit:
                indexed.add(hit.relative_to(VAULT).as_posix())
    return indexed


def check_note_meta(note: Path, text: str) -> list[Finding]:
    rel = note.relative_to(VAULT).as_posix()
    findings: list[Finding] = []
    stem = note.stem

    if BAD_FILENAME_RE.search(note.name):
        findings.append(
            Finding(
                "filename",
                "medium",
                rel,
                0,
                f"文件名含日期后缀（应移到 frontmatter date:）：{note.name}",
                note.name,
            )
        )

    meta = parse_frontmatter(text)
    h1 = extract_h1(text)

    if not meta and not is_index_file(note):
        findings.append(Finding("frontmatter", "low", rel, 1, "无 frontmatter 块", ""))

    if meta:
        for field in ("title", "type"):
            if field not in meta or not str(meta[field]).strip():
                findings.append(
                    Finding("frontmatter", "low", rel, 1, f"缺少 frontmatter 字段: {field}", "")
                )
        title = meta.get("title", "").strip()
        if title:
            if re.search(r"[-_]\d{8}|20\d{2}-\d{2}-\d{2}", title):
                findings.append(
                    Finding("title", "medium", rel, 1, f"title 含日期，应只用 date 字段: {title}", title)
                )
            if h1 and title != h1 and h1 not in title and title not in h1:
                findings.append(
                    Finding(
                        "title",
                        "medium",
                        rel,
                        1,
                        f"title 与 H1 不一致：title={title!r} H1={h1!r}",
                        h1,
                    )
                )
            # 文件名与 title 语义（允许索引表等例外）
            if stem != title and not is_index_file(note):
                if BAD_FILENAME_RE.search(stem) or stem.replace("_", "") != title.replace(" ", ""):
                    if stem not in title and title not in stem:
                        findings.append(
                            Finding(
                                "filename",
                                "low",
                                rel,
                                0,
                                f"文件名 stem 与 title 不一致：{stem!r} vs {title!r}",
                                "",
                            )
                        )

    if h1:
        if re.search(r"[·•]\s*20\d{2}|[-_]\d{8}", h1):
            findings.append(
                Finding("title", "medium", rel, 1, f"H1 含日期后缀（规约禁止）：{h1}", h1)
            )

    return findings


def check_paths_in_note(note: Path, text: str) -> list[Finding]:
    rel = note.relative_to(VAULT).as_posix()
    findings: list[Finding] = []
    for i, line in enumerate(text.splitlines(), 1):
        snippet = line.strip()[:140]
        for m in ABS_PATH_RE.finditer(line):
            raw = normalize_path(m.group(0))
            if raw.endswith("/vs") or raw.endswith("/workbuddy"):
                continue
            if not path_exists(raw):
                sev = "high" if raw.startswith("/Users/sardguo/Desktop") else "medium"
                findings.append(
                    Finding("broken_path", sev, rel, i, raw, snippet)
                )
    return findings


def render_html(findings: list[Finding], stats: dict[str, int], out_dir: Path, note_count: int) -> str:
    by_cat = Counter(f.category for f in findings)
    rows = ""
    for i, f in enumerate(findings[:300], 1):
        rows += (
            f"<tr><td>{i}</td><td>{html.escape(f.category)}</td>"
            f"<td>{html.escape(f.severity)}</td><td><code>{html.escape(f.note)}</code></td>"
            f"<td class='num'>{f.line or ''}</td><td>{html.escape(f.detail)}</td>"
            f"<td class='snip'>{html.escape(f.snippet)}</td></tr>"
        )
    if len(findings) > 300:
        rows += f"<tr><td colspan='7'>… 另有 {len(findings)-300} 条见 findings.csv</td></tr>"

    cards = "".join(
        f"<div class='k'><div class='l'>{html.escape(k)}</div><div class='v'>{v}</div></div>"
        for k, v in stats.items()
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Obsidian 知识库巡检 · {date.today():%Y-%m-%d}</title>
<style>
  body {{ font-family:"PingFang SC",sans-serif; background:#f8fafc; color:#0f172a; margin:0; padding:24px 16px 48px; line-height:1.55; }}
  .wrap {{ max-width:1100px; margin:0 auto; }}
  h1 {{ font-size:22px; margin-bottom:6px; }}
  .meta {{ color:#64748b; font-size:13px; margin-bottom:16px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:10px; margin-bottom:16px; }}
  .k {{ background:#fff; border:1px solid #e2e8f0; border-radius:10px; padding:12px; }}
  .k .l {{ font-size:11px; color:#64748b; }}
  .k .v {{ font-size:22px; font-weight:700; color:#c2410c; }}
  .card {{ background:#fff; border:1px solid #e2e8f0; border-radius:12px; padding:16px; margin-bottom:14px; }}
  h2 {{ font-size:15px; margin:0 0 10px; border-left:4px solid #c2410c; padding-left:8px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12px; }}
  th,td {{ border:1px solid #e2e8f0; padding:6px 8px; text-align:left; vertical-align:top; }}
  th {{ background:#f1f5f9; }}
  .num {{ text-align:right; }}
  code {{ font-size:11px; word-break:break-all; }}
  .snip {{ color:#64748b; max-width:200px; }}
  .tip {{ background:#ecfdf5; border:1px solid #a7f3d0; padding:10px; border-radius:8px; font-size:13px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Obsidian 知识库巡检</h1>
  <p class="meta">生成 {datetime.now():%Y-%m-%d %H:%M} · Vault: {html.escape(str(VAULT))} · 扫描 {note_count} 篇 · 只读未改原文</p>
  <div class="kpis">{cards}</div>
  <p class="tip">孤立 = 未被任何「索引/首页」Wiki 链入的笔记（不含索引页自身）。规约见 Obsidian知识库整理规约。</p>
  <div class="card">
    <h2>按类别</h2>
    <table><thead><tr><th>类别</th><th>条数</th></tr></thead><tbody>
    {''.join(f"<tr><td>{html.escape(k)}</td><td class='num'>{v}</td></tr>" for k,v in by_cat.most_common())}
    </tbody></table>
  </div>
  <div class="card">
    <h2>明细（前 300 条）</h2>
    <table>
      <thead><tr><th>#</th><th>类别</th><th>严重度</th><th>笔记</th><th>行</th><th>说明</th><th>片段</th></tr></thead>
      <tbody>{rows or "<tr><td colspan='7'>无问题</td></tr>"}</tbody>
    </table>
  </div>
  <div class="card">
    <h2>输出</h2>
    <ul>
      <li><code>findings.csv</code> — {len(findings)} 条</li>
      <li><code>report.html</code> — 本页</li>
    </ul>
    <p>目录：<code>{html.escape(str(out_dir))}</code></p>
  </div>
</div>
</body>
</html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Obsidian 知识库巡检（只读）")
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()

    stamp = date.today().strftime("%Y%m%d")
    out_dir = args.output_dir or (WORKSPACE / "暂存" / f"Obsidian巡检_{stamp}")
    if not out_dir.is_absolute():
        out_dir = WORKSPACE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    all_notes, rel_map, stem_map = build_vault_maps()
    index_files = discover_index_files()
    indexed = collect_indexed_notes(index_files, rel_map, stem_map)

    findings: list[Finding] = []
    orphan_count = 0

    for note in all_notes:
        rel = note.relative_to(VAULT).as_posix()
        try:
            text = note.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            findings.append(Finding("read_error", "high", rel, 0, str(exc), ""))
            continue

        if not is_index_file(note) and rel not in indexed:
            orphan_count += 1
            findings.append(
                Finding(
                    "orphan",
                    "medium",
                    rel,
                    0,
                    "未从任何索引/首页 Wiki 链入",
                    "",
                )
            )

        findings.extend(check_note_meta(note, text))
        findings.extend(check_paths_in_note(note, text))

    # sort: severity then category
    sev_order = {"high": 0, "medium": 1, "low": 2}
    findings.sort(key=lambda f: (sev_order.get(f.severity, 9), f.category, f.note, f.line))

    stats = {
        "笔记总数": len(all_notes),
        "索引文件": len(index_files),
        "已接入索引": len(indexed),
        "孤立笔记": orphan_count,
        "断链路径": sum(1 for f in findings if f.category == "broken_path"),
        "规范问题": sum(1 for f in findings if f.category in ("frontmatter", "title", "filename")),
    }

    csv_path = out_dir / "findings.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["category", "severity", "note", "line", "detail", "snippet"])
        w.writeheader()
        for x in findings:
            w.writerow(
                {
                    "category": x.category,
                    "severity": x.severity,
                    "note": x.note,
                    "line": x.line,
                    "detail": x.detail,
                    "snippet": x.snippet,
                }
            )

    report_path = out_dir / "report.html"
    report_path.write_text(render_html(findings, stats, out_dir, len(all_notes)), encoding="utf-8")

    print("=== Obsidian 知识库巡检完成 ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print(f"输出: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

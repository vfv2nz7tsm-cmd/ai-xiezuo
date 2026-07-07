#!/usr/bin/env python3
"""AI 工作台与 Obsidian 断链巡检器（只读扫描，不修改源文件）。"""

from __future__ import annotations

import argparse
import csv
import html
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Iterable

WORKSPACE = Path(__file__).resolve().parents[1]
VAULT = WORKSPACE / "Obsidian知识库"

SCAN_ROOTS = [
    WORKSPACE / "AGENTS.md",
    WORKSPACE / "README.md",
    WORKSPACE / "agent_memory",
    WORKSPACE / "Obsidian知识库",
    WORKSPACE / "Codex能力建设",
    WORKSPACE / "00-每日入口",
]

PATH_PREFIXES = (
    "/Users/sardguo/Desktop/AI工作台",
    "/Users/sardguo/Desktop/鲸锐工作台",
    "/Volumes/Lexar2T",
)

HOME_EXPAND = {
    "~/Desktop/AI工作台": "/Users/sardguo/Desktop/AI工作台",
    "~/Desktop/鲸锐工作台": "/Users/sardguo/Desktop/鲸锐工作台",
}

ABS_PATH_RE = re.compile(
    r"(?:"
    r"/Users/sardguo/Desktop/(?:AI工作台|鲸锐工作台)(?:/[^\s\]`\"'<>|，。；、）\]]+)+"
    r"|~/Desktop/(?:AI工作台|鲸锐工作台)(?:/[^\s\]`\"'<>|，。；、）\]]+)+"
    r"|/Volumes/Lexar2T(?:/[^\s\]`\"'<>|，。；、）\]]+)+"
    r")"
)

WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")

DEPRECATED_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("lexar_workbuddy", re.compile(r"/Volumes/Lexar2T/workbuddy", re.I)),
    ("lexar_vscode", re.compile(r"/Volumes/Lexar2T/vs\s*code", re.I)),
    ("workbuddy_private", re.compile(r"(?:^|[^\w])workbuddy/|/workbuddy/", re.I)),
    ("vscode_private", re.compile(r"(?:^|[^\w])vs\s+code/", re.I)),
]

STALE_LEXAR_TRUE_SOURCE_RE = re.compile(
    r"/Volumes/Lexar2T/AI协作/",
    re.I,
)
STALE_LEXAR_NEGATION_RE = re.compile(
    r"(非真源|不再是|已废弃|已合并|合并到|成为唯一|历史|可选备份|不要|禁止|勿|不再|旧真源|仅.*备份|作历史)",
    re.I,
)
STALE_LEXAR_POSITIVE_RE = re.compile(
    r"(真源|唯一指定|当前工作目录|WORKDIR|工作目录是|指定.*工作)",
    re.I,
)

# 规约/说明句中的「禁止 workbuddy、Lexar 历史来源」等不算废弃目录风险
POLICY_NEGATION_RE = re.compile(
    r"(禁止|严禁|勿|不要|不得|不应|已废弃|已停用|不再是|非真源|历史来源|可选备份|"
    r"合并到|已合并|重建|说明句|规约|废弃.*目录|目录.*废弃|BUG-|未发现.*重建|"
    r"不再.*真源|不要.*默认|严禁.*重建)",
    re.I,
)

GOVERNANCE_FILE_NAMES = frozenset(
    {"AGENTS.md", "CLAUDE.md", "README.md", "USER.md", "obsidian_vault_rules.md"}
)

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


@dataclass
class Finding:
    category: str
    severity: str
    file: str
    line: int
    detail: str
    snippet: str
    risk_score: int = 0


@dataclass
class AuditResult:
    broken_paths: list[Finding] = field(default_factory=list)
    stale_lexar: list[Finding] = field(default_factory=list)
    deprecated: list[Finding] = field(default_factory=list)
    ignored_refs: list[Finding] = field(default_factory=list)
    wiki_warnings: list[Finding] = field(default_factory=list)
    frontmatter_warnings: list[Finding] = field(default_factory=list)

    def all_risks(self) -> list[Finding]:
        items = (
            self.broken_paths
            + self.stale_lexar
            + self.deprecated
            + self.wiki_warnings
        )
        return sorted(items, key=lambda f: (-f.risk_score, f.category, f.file, f.line))


def iter_markdown_files() -> Iterable[Path]:
    seen: set[Path] = set()
    for root in SCAN_ROOTS:
        if root.is_file() and root.suffix == ".md":
            if root not in seen:
                seen.add(root)
                yield root
            continue
        if not root.exists():
            continue
        for p in sorted(root.rglob("*.md")):
            rp = p.resolve()
            if rp not in seen:
                seen.add(rp)
                yield rp


def normalize_path(raw: str) -> str:
    p = raw.rstrip(".,;:)」』\"'")
    for k, v in HOME_EXPAND.items():
        if p.startswith(k):
            p = v + p[len(k) :]
    return p


def path_exists_on_disk(p: str) -> bool:
    if any(ch in p for ch in "*?{}"):
        return True
    if p.endswith("/.venv") or p.endswith(".venv") or "/.venv/" in p:
        return True
    path = Path(p)
    if path.exists():
        return True
    # 文档常省略扩展名
    if path.suffix == "" and path.with_suffix(".md").exists():
        return True
    if path.suffix == "" and path.with_suffix(".html").exists():
        return True
    return False


def extract_paths_from_line(line: str) -> list[str]:
    found = []
    for m in ABS_PATH_RE.finditer(line):
        found.append(normalize_path(m.group(0)))
    return found


def is_stale_lexar_true_source(line: str) -> bool:
    if not STALE_LEXAR_TRUE_SOURCE_RE.search(line):
        return False
    if STALE_LEXAR_NEGATION_RE.search(line):
        return False
    if STALE_LEXAR_POSITIVE_RE.search(line):
        return True
    # 单独出现 Lexar AI协作 路径且上下文像目录说明
    if "AI协作" in line and any(w in line for w in ("路径", "目录", "位于", "在 `", "在'", "→")):
        return True
    return False


def parse_frontmatter(text: str) -> dict[str, str]:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}
    block = m.group(1)
    meta: dict[str, str] = {}
    for line in block.splitlines():
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


def build_vault_index(vault: Path) -> dict[str, list[Path]]:
    by_stem: dict[str, list[Path]] = defaultdict(list)
    by_rel: dict[str, Path] = {}
    if not vault.exists():
        return {"stem": by_stem, "rel": by_rel}  # type: ignore
    for p in vault.rglob("*.md"):
        rel = p.relative_to(vault).as_posix()
        stem = p.stem
        by_stem[stem].append(p)
        by_rel[rel[:-3] if rel.endswith(".md") else rel] = p
        by_rel[stem] = p
    return {"stem": by_stem, "rel": by_rel}  # type: ignore


def resolve_wiki_target(target: str, vault: Path, vault_index: dict) -> tuple[bool, str]:
    target = target.strip()
    if not target or target.startswith("http"):
        return True, "external or empty"

    rel_map: dict[str, Path] = vault_index["rel"]
    stem_map: dict[str, list[Path]] = vault_index["stem"]

    candidates = [
        vault / f"{target}.md",
        vault / target,
    ]
    if "/" not in target:
        candidates.append(vault / f"{target}.md")

    for c in candidates:
        if c.exists():
            return True, str(c.relative_to(WORKSPACE))

    key = target.replace("\\", "/")
    if key in rel_map and rel_map[key].exists():
        return True, str(rel_map[key].relative_to(WORKSPACE))

    # 仅文件名
    base = Path(target).name
    stem = Path(base).stem
    hits = stem_map.get(stem, [])
    if len(hits) == 1:
        return True, f"unique stem match: {hits[0].relative_to(WORKSPACE)}"
    if len(hits) > 1:
        return False, f"ambiguous stem '{stem}' ({len(hits)} files)"
    return False, "not found in vault"


def should_skip_file(path: Path) -> bool:
    s = str(path)
    skip = (
        "/agent_memory/archive/",
        "/lexar_offline_queue/",
        "/_synced/",
        "/记忆备份/",
        "/暂存/归档/",
        "/暂存/AI工作台巡检_",
        "/_离线快照/",
        "/04-临时输出/",
    )
    return any(part in s for part in skip)


def is_deprecated_reference(line: str) -> bool:
    if not any(pat.search(line) for _, pat in DEPRECATED_PATTERNS):
        return False
    return bool(
        re.search(r"(废弃|禁止|已停用|不再|不要|BUG-|勿|已删除|未发现.*重建)", line, re.I)
    )


def is_governance_policy_line(line: str, rel_file: str) -> bool:
    """AGENTS.md 等规约文件中说明「禁止 workbuddy / Lexar 历史来源」的句子。"""
    base = Path(rel_file).name
    in_governance = base in GOVERNANCE_FILE_NAMES or rel_file.startswith("Codex能力建设/")
    if in_governance and POLICY_NEGATION_RE.search(line):
        return True
    return is_deprecated_reference(line)


def deprecated_ignore_reason(line: str, rel_file: str, label: str) -> str | None:
    if is_governance_policy_line(line, rel_file):
        return "规约/说明句白名单（禁止或历史来源表述）"
    if is_deprecated_reference(line):
        return "说明性否定句（废弃/禁止/勿）"
    return None


def scan_file(path: Path, vault_index: dict, result: AuditResult) -> None:
    if should_skip_file(path):
        return
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        result.broken_paths.append(
            Finding("broken_path", "high", str(path), 0, f"无法读取: {exc}", "", 90)
        )
        return

    rel_file = str(path.relative_to(WORKSPACE)) if path.is_relative_to(WORKSPACE) else str(path)

    # frontmatter（仅 Obsidian 库内或全量 md 均检查）
    if path.suffix == ".md":
        meta = parse_frontmatter(text)
        if text.startswith("---") and meta:
            missing = [k for k in ("title", "date", "type") if k not in meta or not meta[k]]
            if missing:
                result.frontmatter_warnings.append(
                    Finding(
                        "frontmatter",
                        "low",
                        rel_file,
                        1,
                        f"缺少 frontmatter 字段: {', '.join(missing)}",
                        "",
                        10,
                    )
                )
        elif path.is_relative_to(VAULT) and path.name not in ("首页.md",):
            # vault 内无 frontmatter 也提示
            if not text.startswith("---"):
                result.frontmatter_warnings.append(
                    Finding(
                        "frontmatter",
                        "low",
                        rel_file,
                        1,
                        "无 frontmatter 块",
                        "",
                        8,
                    )
                )

    for i, line in enumerate(text.splitlines(), 1):
        snippet = line.strip()[:160]

        for raw in extract_paths_from_line(line):
            if raw.endswith("/vs") or raw.endswith("/workbuddy"):
                continue
            if not path_exists_on_disk(raw):
                sev = "high" if raw.startswith("/Users/sardguo/Desktop") else "medium"
                score = 85 if sev == "high" else 60
                result.broken_paths.append(
                    Finding("broken_path", sev, rel_file, i, raw, snippet, score)
                )

        if is_stale_lexar_true_source(line):
            result.stale_lexar.append(
                Finding(
                    "stale_lexar",
                    "high",
                    rel_file,
                    i,
                    "Lexar2T/AI协作 可能被当作当前真源",
                    snippet,
                    80,
                )
            )

        for label, pat in DEPRECATED_PATTERNS:
            if not pat.search(line):
                continue
            ignore_reason = deprecated_ignore_reason(line, rel_file, label)
            if ignore_reason:
                result.ignored_refs.append(
                    Finding(
                        "ignored_ref",
                        "info",
                        rel_file,
                        i,
                        f"{label}: {ignore_reason}",
                        snippet,
                        0,
                    )
                )
                continue
            result.deprecated.append(
                Finding(
                    "deprecated",
                    "medium",
                    rel_file,
                    i,
                    label,
                    snippet,
                    55,
                )
            )

        for m in WIKI_LINK_RE.finditer(line):
            if not path.is_relative_to(VAULT) and "Obsidian知识库" not in rel_file:
                # 也扫描非 vault 文件中的 wiki 链接
                pass
            ok, note = resolve_wiki_target(m.group(1), VAULT, vault_index)
            if not ok:
                result.wiki_warnings.append(
                    Finding(
                        "wiki_link",
                        "medium",
                        rel_file,
                        i,
                        f"[[{m.group(1)}]] → {note}",
                        snippet,
                        50,
                    )
                )


def write_csv(path: Path, rows: list[Finding], extra_fields: list[str] | None = None) -> None:
    fields = ["category", "severity", "file", "line", "detail", "snippet", "risk_score"]
    if extra_fields:
        fields = extra_fields
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(
                {
                    "category": r.category,
                    "severity": r.severity,
                    "file": r.file,
                    "line": r.line,
                    "detail": r.detail,
                    "snippet": r.snippet,
                    "risk_score": r.risk_score,
                }
            )


def render_html(out_dir: Path, result: AuditResult, scanned: int) -> str:
    risks = result.all_risks()[:20]
    top_rows = "".join(
        f"<tr><td>{i}</td><td>{html.escape(r.severity)}</td><td>{html.escape(r.category)}</td>"
        f"<td><code>{html.escape(r.file)}</code></td><td class='num'>{r.line}</td>"
        f"<td>{html.escape(r.detail)}</td><td class='num'>{r.risk_score}</td></tr>"
        for i, r in enumerate(risks, 1)
    )

    def stat_card(label: str, val: int, color: str = "") -> str:
        style = f"border-color:{color};" if color else ""
        return f"<div class='k' style='{style}'><div class='l'>{html.escape(label)}</div><div class='v'>{val}</div></div>"

    summary = [
        ("扫描 Markdown 文件", scanned),
        ("断链绝对路径", len(result.broken_paths)),
        ("Lexar 旧真源表述", len(result.stale_lexar)),
        ("废弃目录引用", len(result.deprecated)),
        ("已忽略旧路径说明", len(result.ignored_refs)),
        ("Obsidian 链接告警", len(result.wiki_warnings)),
        ("Frontmatter 提示", len(result.frontmatter_warnings)),
    ]

    cat_counter = Counter()
    for bucket in (
        result.broken_paths,
        result.stale_lexar,
        result.deprecated,
        result.wiki_warnings,
    ):
        for f in bucket:
            cat_counter[f.category] += 1

    cat_table = "".join(
        f"<tr><td>{html.escape(k)}</td><td class='num'>{v}</td></tr>"
        for k, v in cat_counter.most_common()
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI 工作台断链巡检 · {date.today():%Y-%m-%d}</title>
<style>
  body {{ font-family:"PingFang SC","Microsoft YaHei",sans-serif; background:#f8fafc; color:#0f172a; margin:0; padding:24px 16px 48px; line-height:1.55; }}
  .wrap {{ max-width:1100px; margin:0 auto; }}
  h1 {{ font-size:24px; margin-bottom:6px; }}
  .meta {{ color:#64748b; font-size:14px; margin-bottom:18px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:10px; margin-bottom:16px; }}
  .k {{ background:#fff; border:1px solid #e2e8f0; border-radius:12px; padding:12px; }}
  .k .l {{ font-size:12px; color:#64748b; }}
  .k .v {{ font-size:24px; font-weight:700; color:#c2410c; font-variant-numeric:tabular-nums; }}
  .card {{ background:#fff; border:1px solid #e2e8f0; border-radius:14px; padding:18px 20px; margin-bottom:14px; }}
  h2 {{ font-size:16px; margin:0 0 10px; border-left:4px solid #c2410c; padding-left:10px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th,td {{ border:1px solid #e2e8f0; padding:7px 9px; text-align:left; vertical-align:top; }}
  th {{ background:#f1f5f9; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  code {{ font-size:12px; word-break:break-all; }}
  .tip {{ background:#ecfdf5; border:1px solid #a7f3d0; padding:10px 12px; border-radius:8px; font-size:13px; color:#065f46; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>AI 工作台与 Obsidian 断链巡检</h1>
  <p class="meta">生成 {date.today():%Y-%m-%d %H:%M} · 工作区 {html.escape(str(WORKSPACE))} · 只读扫描，未修改任何源文件</p>
  <div class="kpis">
    {''.join(stat_card(l, v) for l, v in summary)}
  </div>
  <p class="tip">风险分：断链路径 85 · Lexar 旧真源 80 · 废弃目录 55 · Wiki 链接 50 · Frontmatter 8–10</p>
  <div class="card">
    <h2>按类别统计</h2>
    <table><thead><tr><th>类别</th><th>条数</th></tr></thead><tbody>{cat_table}</tbody></table>
  </div>
  <div class="card">
    <h2>Top 20 风险引用</h2>
    <table>
      <thead><tr><th>#</th><th>严重度</th><th>类别</th><th>文件</th><th>行</th><th>说明</th><th>分</th></tr></thead>
      <tbody>{top_rows or "<tr><td colspan='7'>无</td></tr>"}</tbody>
    </table>
  </div>
  <div class="card">
    <h2>输出文件</h2>
    <ul>
      <li><code>broken_paths.csv</code> — {len(result.broken_paths)} 条</li>
      <li><code>stale_lexar_refs.csv</code> — {len(result.stale_lexar) + len(result.deprecated)} 条（Lexar {len(result.stale_lexar)} + 废弃 {len(result.deprecated)}）</li>
      <li><code>ignored_refs.csv</code> — {len(result.ignored_refs)} 条（规约说明句白名单）</li>
      <li><code>obsidian_link_warnings.csv</code> — {len(result.wiki_warnings)} 条</li>
      <li><code>frontmatter_warnings.csv</code> — {len(result.frontmatter_warnings)} 条</li>
      <li><code>report.html</code> — 本报告</li>
    </ul>
    <p>目录：<code>{html.escape(str(out_dir))}</code></p>
  </div>
</div>
</body>
</html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="AI 工作台与 Obsidian 断链巡检")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="输出目录，默认 暂存/AI工作台巡检_YYYYMMDD",
    )
    args = parser.parse_args()

    stamp = date.today().strftime("%Y%m%d")
    out_dir = args.output_dir or (WORKSPACE / "暂存" / f"AI工作台巡检_{stamp}")
    if not out_dir.is_absolute():
        out_dir = WORKSPACE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    vault_index = build_vault_index(VAULT)
    result = AuditResult()
    files = list(iter_markdown_files())

    for fp in files:
        scan_file(fp, vault_index, result)

    # deprecated 单独也写入 stale csv? User asked stale_lexar_refs.csv and separate files
    write_csv(out_dir / "broken_paths.csv", result.broken_paths)
    write_csv(out_dir / "stale_lexar_refs.csv", result.stale_lexar + result.deprecated)
    write_csv(out_dir / "ignored_refs.csv", result.ignored_refs)
    write_csv(out_dir / "obsidian_link_warnings.csv", result.wiki_warnings)
    write_csv(out_dir / "frontmatter_warnings.csv", result.frontmatter_warnings)

    report_path = out_dir / "report.html"
    report_path.write_text(render_html(out_dir, result, len(files)), encoding="utf-8")

    print("=== AI 工作台断链巡检完成 ===")
    print(f"扫描文件数：{len(files)}")
    print(f"断链路径：{len(result.broken_paths)}")
    print(f"Lexar 旧真源：{len(result.stale_lexar)}")
    print(f"废弃目录：{len(result.deprecated)}")
    print(f"已忽略说明句：{len(result.ignored_refs)}")
    print(f"Wiki 链接告警：{len(result.wiki_warnings)}")
    print(f"Frontmatter 提示：{len(result.frontmatter_warnings)}")
    print(f"输出目录：{out_dir}")
    print(f"  - {report_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

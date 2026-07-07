#!/usr/bin/env python3
"""批量修复 AI 工作台活跃文档中的已知断链（不碰 archive / 记忆备份 / 暂存归档）。"""

from __future__ import annotations

import re
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]

SKIP_PARTS = (
    "/agent_memory/archive/",
    "/lexar_offline_queue/",
    "/记忆备份/",
    "/暂存/归档/",
    "/暂存/AI工作台巡检_",
    "/_离线快照/",
    "/04-临时输出/",
    "/desktop-ai-workspace-offline-sync/",
)

SCAN_DIRS = [
    WORKSPACE / "Obsidian知识库",
    WORKSPACE / "agent_memory",
    WORKSPACE / "Codex能力建设",
    WORKSPACE / "00-每日入口",
    WORKSPACE / "02-AI上下文包",
]
SCAN_FILES = [WORKSPACE / "AGENTS.md", WORKSPACE / "README.md", WORKSPACE / "USER.md"]

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "/Users/sardguo/Desktop/AI工作台/Codex能力建设/Agent技能总索引_20260602.html",
        "/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/Agent技能总索引_20260602.html",
    ),
    (
        "~/Desktop/AI工作台/Codex能力建设/Agent技能总索引_20260602.html",
        "~/Desktop/AI工作台/Codex能力建设/索引与Skills/Agent技能总索引_20260602.html",
    ),
    (
        "/Users/sardguo/Desktop/AI工作台/scripts/",
        "/Users/sardguo/Desktop/AI工作台/脚本/",
    ),
    ("~/Desktop/AI工作台/scripts/", "~/Desktop/AI工作台/脚本/"),
    (
        "Codex能力建设/企微真实登录配置指南_20260602.html",
        "Codex能力建设/交接与配置/企微真实登录配置指南_20260602.html",
    ),
    (
        "/Users/sardguo/Desktop/AI工作台/AI工作台环境清单.md",
        "/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/AI工作台环境清单_20260609.md",
    ),
    (
        "/Users/sardguo/Desktop/AI工作台/AI工作台环境清单.html",
        "/Users/sardguo/Desktop/AI工作台/Codex能力建设/索引与Skills/AI工作台环境清单_20260609.html",
    ),
    (
        "Codex能力建设/AI工作台环境清单_20260609.html",
        "Codex能力建设/索引与Skills/AI工作台环境清单_20260609.html",
    ),
    (
        "/Users/sardguo/Desktop/AI工作台/99-同步说明/README.md",
        "/Users/sardguo/Desktop/AI工作台/脚本/jingrui_daily/README.md",
    ),
    (
        "/Volumes/Lexar2T/AI协作/AGENTS.md",
        "/Users/sardguo/Desktop/AI工作台/AGENTS.md",
    ),
    (
        "/Volumes/Lexar2T/AI协作/",
        "/Users/sardguo/Desktop/AI工作台/",
    ),
    (
        "[[鲸锐体育/学习资料/鲸锐体育集团汇报-成交型内容营销落地方案|",
        "[[鲸锐体育/学习资料/成交型内容营销落地方案|",
    ),
    (
        "[[鲸锐体育/学习资料/鲸锐体育集团汇报-成交型内容营销落地方案]]",
        "[[鲸锐体育/学习资料/成交型内容营销落地方案]]",
    ),
    (
        "[[鲸锐工作台/技术系统/05_小麦并轨对接/阶段性收尾_20260626]]",
        "[[鲸锐体育/技术系统/小麦并轨对接_阶段性收尾_20260626]]",
    ),
    ("[[日报系统]]", "[[鲸锐体育/日报系统/日报系统索引|日报系统]]"),
    (
        "[[开放待办核验_20260627]]",
        "`~/Desktop/AI工作台/00-每日入口/开放待办核验_20260627.md`",
    ),
    ("scripts/sync_lexar_offline_queue.sh", "脚本/sync_lexar_offline_queue.sh"),
    (
        "/Volumes/Lexar2T/AI协作/脚本/sync_ai_memory_mirror.sh",
        "/Users/sardguo/Desktop/AI工作台/脚本/sync_ai_memory_mirror.sh",
    ),
]

MEDVI_TABLE = """| 文件 | 用途 |
|---|---|
| `~/Desktop/鲸锐工作台/营销/06_获客体系/启动与KPI/集团决策启动包.html` | 给集团老板 · Medvi 映射 + 3 项决策 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/执行手册/校区长每日执行手册.html` | 发给 8 校长 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/执行手册/总部每日操作手册.html` | 总部自用 SOP |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/朋友圈文案库.md` | 20 条文案 + AI 出图提示词 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/执行手册/总部转化话术库.html` | 加微后承接与成交 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/内容日历/首周内容日历.html` | 6/4–6/10 每日图+文 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/内容日历/第二周内容日历_20260611-0617.html` | 6/11–6/17 · 对齐 40天 Day08–14 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/启动与KPI/40天海报生产流水线_第2周批次_20260604.html` | 总部 16:00 出图 SOP |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/启动与KPI/获客KPI周报模板.html` | 周五 18:00 提交 |
| `~/Desktop/鲸锐工作台/营销/06_获客体系/启动与KPI/校长群启动通知.html` | 复制粘贴即发 |

> HTML 成品均在 `~/Desktop/鲸锐工作台/营销/06_获客体系/`，浏览器直接打开。"""


def should_skip(path: Path) -> bool:
    s = str(path)
    return any(part in s for part in SKIP_PARTS)


def iter_files() -> list[Path]:
    out: list[Path] = []
    for f in SCAN_FILES:
        if f.exists():
            out.append(f)
    for root in SCAN_DIRS:
        if not root.exists():
            continue
        for p in root.rglob("*.md"):
            if not should_skip(p):
                out.append(p)
    return sorted(set(out))


def patch_lexar_mirror_table(text: str) -> str:
    old = """| 真源 | `/Volumes/Lexar2T/AI协作/agent_memory/` |
| 桌面镜像 | `/Users/sardguo/Desktop/AI工作台/agent_memory/` |"""
    new = """| 当前真源 | `/Users/sardguo/Desktop/AI工作台/agent_memory/` |
| Lexar 可选镜像 | `/Volumes/Lexar2T/AI协作/agent_memory/`（挂盘时） |"""
    return text.replace(old, new)


def patch_medvi(text: str) -> str:
    pattern = re.compile(
        r"\| 文件 \| 用途 \|\n\|---\|---\|\n(?:\|.*\n)+?\n> HTML 成品均在.*\n",
        re.MULTILINE,
    )
    return pattern.sub(MEDVI_TABLE + "\n\n", text, count=1)


def main() -> int:
    changed: list[str] = []
    for path in iter_files():
        text = path.read_text(encoding="utf-8")
        orig = text
        if path.name == "Lexar桌面记忆镜像同步.md":
            text = patch_lexar_mirror_table(text)
        if path.name == "Medvi式获客体系.md":
            text = patch_medvi(text)
        for old, new in REPLACEMENTS:
            text = text.replace(old, new)
        if text != orig:
            path.write_text(text, encoding="utf-8")
            changed.append(str(path.relative_to(WORKSPACE)))
    print(f"已修复 {len(changed)} 个文件：")
    for c in changed:
        print(f"  - {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

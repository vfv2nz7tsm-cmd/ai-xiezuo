#!/usr/bin/env python3
"""校区映射：全系统唯一配置源加载与归一化。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

_PKG_ROOT = Path(__file__).resolve().parents[1]
_DEFAULT_ALIASES = _PKG_ROOT / "config" / "campus_aliases.json"
_DEFAULT_RECONCILE = _PKG_ROOT / "config" / "xiaomai_reconcile.json"

_cached_aliases: Optional[dict] = None
_cached_reconcile: Optional[dict] = None


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_campus_aliases(path: Optional[Path] = None) -> dict:
    global _cached_aliases
    if _cached_aliases is not None and path is None:
        return _cached_aliases
    cfg_path = path or _DEFAULT_ALIASES
    data = _load_json(cfg_path)
    if path is None:
        _cached_aliases = data
    return data


def load_reconcile_config(path: Optional[Path] = None) -> dict:
    global _cached_reconcile
    if _cached_reconcile is not None and path is None:
        return _cached_reconcile
    cfg_path = path or _DEFAULT_RECONCILE
    data = _load_json(cfg_path)
    if path is None:
        _cached_reconcile = data
    return data


def standard_campuses() -> List[str]:
    return list(load_campus_aliases().get("standard_campuses", []))


def normalize_campus(name: str) -> str:
    if not name:
        return name
    cfg = load_campus_aliases()
    mapping = {}
    mapping.update(cfg.get("xiaomai_short_to_standard", {}))
    mapping.update(cfg.get("display_short_to_standard", {}))
    stripped = name.strip()
    if stripped in mapping:
        return mapping[stripped]
    if stripped.endswith("校区"):
        return stripped
    candidate = f"{stripped}校区"
    if candidate in cfg.get("standard_campuses", []):
        return candidate
    return stripped


def campus_inst_map() -> Dict[str, str]:
    return dict(load_campus_aliases().get("inst_ids", {}))


def inst_to_standard_campus(inst_id: str) -> Optional[str]:
    for short_name, iid in campus_inst_map().items():
        if str(iid) == str(inst_id):
            return normalize_campus(short_name)
    return None

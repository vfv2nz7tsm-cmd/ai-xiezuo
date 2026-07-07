#!/usr/bin/env python3
"""
小麦「学员报读课程」Excel/CSV 导入前预检器（只读本地，不写生产、不上传）。

用法:
  python3 脚本/xiaomai_course_package_preflight.py --input 脚本/fixtures/xiaomai_course_package/sample_course_packages.csv
  python3 脚本/xiaomai_course_package_preflight.py --generate-sample
  python3 脚本/xiaomai_course_package_preflight.py --generate-sample --strict  # error 时 exit 2
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

WORKSPACE = Path(__file__).resolve().parents[1]
DEFAULT_OUT_PARENT = WORKSPACE / "暂存"
FIXTURE_SAMPLE = WORKSPACE / "脚本" / "fixtures" / "xiaomai_course_package" / "sample_course_packages.csv"
CAMPUS_ALIASES_PATH = Path.home() / "Desktop/鲸锐工作台/技术系统/05_小麦并轨对接/config/campus_aliases.json"

# ── 配置区：列名候选（与 import_course_inventory.py 对齐，不确定的列放这里） ──

HEADER_ALIASES: Dict[str, str] = {
    "学员姓名": "student_name",
    "student_name": "student_name",
    "手机号": "phone",
    "家长手机": "phone",
    "联系电话": "phone",
    "phone": "phone",
    "所在班级": "class_names",
    "班级": "class_names",
    "class_names": "class_names",
    "课程名称": "course_name",
    "course_name": "course_name",
    "课程类型": "course_type",
    "course_type": "course_type",
    "购买数量": "purchased_qty",
    "购买课时": "purchased_qty",
    "赠送数量": "gifted_qty",
    "赠送课时": "gifted_qty",
    "消耗数量": "consumed_qty",
    "消耗课时": "consumed_qty",
    "退转数量": "transferred_qty",
    "退转课时": "transferred_qty",
    "剩余数量": "sheet_remaining_qty",
    "剩余课时": "sheet_remaining_qty",
    "剩余课消金额": "remaining_amount",
    "课消金额": "consume_amount",
    "到期时间": "expire_date",
    "有效期": "expire_date",
    "有效期至": "expire_date",
    "校区": "campus",
    "campus": "campus",
}

REQUIRED_COLUMN_GROUPS: Dict[str, List[str]] = {
    "student_name": ["学员姓名", "student_name"],
    "course_name": ["课程名称", "course_name"],
    "purchased_qty": ["购买数量", "购买课时"],
    "consumed_qty": ["消耗数量", "消耗课时"],
    "sheet_remaining_qty": ["剩余数量", "剩余课时"],
    "remaining_amount": ["剩余课消金额"],
}

OPTIONAL_COLUMN_GROUPS: Dict[str, List[str]] = {
    "phone": ["手机号", "家长手机", "联系电话"],
    "gifted_qty": ["赠送数量", "赠送课时"],
    "transferred_qty": ["退转数量", "退转课时"],
    "expire_date": ["到期时间", "有效期", "有效期至"],
    "campus": ["校区"],
    "class_names": ["所在班级", "班级"],
}

# 日报/经营 10 校区
ALL_TEN_CAMPUSES: List[str] = [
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
]

# 小麦课包导出 8 校区（顶栏切换）
EXPORT_EIGHT_CAMPUSES: List[str] = [
    "一中校区",
    "二中校区",
    "吴忠校区",
    "阅海校区",
    "实验二小校区",
    "湖畔校区",
    "十二小校区",
    "中海环宇校区",
]

CAMPUS_SHORT_ALIASES: Dict[str, str] = {
    "一中": "一中校区",
    "二中": "二中校区",
    "吴忠": "吴忠校区",
    "阅海": "阅海校区",
    "实验二小": "实验二小校区",
    "湖畔": "湖畔校区",
    "十二小": "十二小校区",
    "12小": "十二小校区",
    "中海环宇": "中海环宇校区",
    "十七小": "中海环宇校区",
    "17小": "中海环宇校区",
    "极速游隼": "极速游隼校区",
    "吴忠万达": "吴忠万达校区",
    "吴忠金塔": "吴忠金塔校区",
    "万达": "吴忠万达校区",
    "金塔": "吴忠金塔校区",
}

_CAMPUS_ALIASES_CACHE: Optional[Dict[str, str]] = None


def load_campus_aliases() -> Dict[str, str]:
    base = dict(CAMPUS_SHORT_ALIASES)
    if CAMPUS_ALIASES_PATH.exists():
        try:
            data = json.loads(CAMPUS_ALIASES_PATH.read_text(encoding="utf-8"))
            for key in ("xiaomai_short_to_standard", "display_short_to_standard"):
                block = data.get(key)
                if isinstance(block, dict):
                    base.update({str(k): str(v) for k, v in block.items()})
        except (OSError, json.JSONDecodeError):
            pass
    return base


def get_campus_aliases() -> Dict[str, str]:
    global _CAMPUS_ALIASES_CACHE
    if _CAMPUS_ALIASES_CACHE is None:
        _CAMPUS_ALIASES_CACHE = load_campus_aliases()
    return _CAMPUS_ALIASES_CACHE


CAMPUS_FILENAME_HINTS: List[Tuple[str, str]] = [
    ("中海环宇", "中海环宇校区"),
    ("十七小", "中海环宇校区"),
    ("17小", "中海环宇校区"),
    ("十二小", "十二小校区"),
    ("12小", "十二小校区"),
    ("实验二小", "实验二小校区"),
    ("极速游隼", "极速游隼校区"),
    ("吴忠万达", "吴忠万达校区"),
    ("吴忠金塔", "吴忠金塔校区"),
    ("吴忠", "吴忠校区"),
    ("一中", "一中校区"),
    ("二中", "二中校区"),
    ("阅海", "阅海校区"),
    ("湖畔", "湖畔校区"),
]

QTY_TOLERANCE = 0.05
CALC_DIFF_THRESHOLD = 1.0


@dataclass
class Warning:
    severity: str  # error | warn | info
    category: str
    row_index: Optional[int]
    detail: str
    field: str = ""
    value_hint: str = ""


@dataclass
class PreflightResult:
    input_path: Path
    row_count: int = 0
    detected_campus: str = ""
    column_map: Dict[str, str] = field(default_factory=dict)
    missing_required: List[str] = field(default_factory=list)
    warnings: List[Warning] = field(default_factory=list)
    normalized_rows: List[Dict[str, Any]] = field(default_factory=list)
    name_missing_rate: float = 0.0
    phone_missing_rate: float = 0.0
    reader_mode: str = "csv"
    duplicate_count: int = 0


def today_tag() -> str:
    return date.today().strftime("%Y%m%d")


def default_out_dir() -> Path:
    return DEFAULT_OUT_PARENT / f"小麦课包预检_{today_tag()}"


def mask_phone(phone: Any) -> str:
    digits = re.sub(r"\D", "", str(phone or ""))
    if not digits:
        return ""
    tail = digits[-4:] if len(digits) >= 4 else digits
    return f"***{tail}"


def parse_quantity(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text or text in {"-", "—", "无", "null", "None", "nan"}:
        return None
    text = text.replace(",", "").replace("，", "")
    m = re.search(r"-?\d+(?:\.\d+)?", text)
    return float(m.group()) if m else None


def normalize_campus(name: str) -> str:
    stripped = (name or "").strip()
    if not stripped:
        return ""
    aliases = get_campus_aliases()
    if stripped in aliases:
        return aliases[stripped]
    if stripped.endswith("校区"):
        return stripped
    candidate = f"{stripped}校区"
    if candidate in ALL_TEN_CAMPUSES or candidate in EXPORT_EIGHT_CAMPUSES:
        return candidate
    return stripped


def detect_campus_from_filename(path: Path) -> str:
    stem = path.stem
    for hint, campus in CAMPUS_FILENAME_HINTS:
        if hint in stem:
            return campus
    for campus in ALL_TEN_CAMPUSES + EXPORT_EIGHT_CAMPUSES:
        short = campus.replace("校区", "")
        if short in stem or campus in stem:
            return campus
    return ""


def find_header_row(matrix: List[List[Any]]) -> int:
    for idx, row in enumerate(matrix[:20]):
        cells = {str(c).strip() for c in row if c is not None and str(c).strip()}
        if "学员姓名" in cells or "student_name" in cells:
            return idx
    return 0


def normalize_headers(raw_headers: Iterable[Any]) -> List[str]:
    out: List[str] = []
    for h in raw_headers:
        key = str(h).strip() if h is not None else ""
        out.append(HEADER_ALIASES.get(key, key))
    return out


def resolve_column_map(headers: Sequence[str]) -> Dict[str, str]:
    """field -> actual header key used in normalized rows."""
    header_set = {h for h in headers if h}
    raw_to_norm = {str(k): v for k, v in HEADER_ALIASES.items()}
    present_norm = set(headers)

    mapping: Dict[str, str] = {}
    for field, candidates in {**REQUIRED_COLUMN_GROUPS, **OPTIONAL_COLUMN_GROUPS}.items():
        for cand in candidates:
            norm = HEADER_ALIASES.get(cand, cand)
            if norm in present_norm:
                mapping[field] = norm
                break
            if cand in header_set:
                mapping[field] = cand
                break
    return mapping


def missing_required_fields(column_map: Dict[str, str]) -> List[str]:
    return [f for f in REQUIRED_COLUMN_GROUPS if f not in column_map]


def read_csv_matrix(path: Path) -> Tuple[List[str], List[Dict[str, Any]], str]:
    for encoding in ("utf-8-sig", "utf-8", "gbk", "gb18030"):
        try:
            with path.open(encoding=encoding, newline="") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return [], [], "csv"
                headers = normalize_headers(reader.fieldnames)
                field_map = {
                    orig: headers[i] for i, orig in enumerate(reader.fieldnames)
                }
                rows: List[Dict[str, Any]] = []
                for raw in reader:
                    item: Dict[str, Any] = {}
                    for orig, val in raw.items():
                        if not orig:
                            continue
                        item[field_map.get(orig, HEADER_ALIASES.get(orig.strip(), orig.strip()))] = val
                    rows.append(item)
                return headers, rows, f"csv({encoding})"
        except UnicodeDecodeError:
            continue
    raise ValueError(f"无法识别 CSV 编码: {path}")


def read_xlsx_openpyxl(path: Path) -> Tuple[List[str], List[Dict[str, Any]], str]:
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    matrix = [[cell for cell in row] for row in ws.iter_rows(values_only=True)]
    wb.close()
    if not matrix:
        return [], [], "openpyxl"

    header_idx = find_header_row(matrix)
    headers = normalize_headers(matrix[header_idx])
    rows: List[Dict[str, Any]] = []
    for row in matrix[header_idx + 1 :]:
        if not row or all(v is None or str(v).strip() == "" for v in row):
            continue
        item: Dict[str, Any] = {}
        for i, h in enumerate(headers):
            if not h or i >= len(row):
                continue
            item[h] = row[i]
        rows.append(item)
    return headers, rows, "openpyxl"


def read_xlsx_pandas(path: Path) -> Tuple[List[str], List[Dict[str, Any]], str]:
    import pandas as pd

    df = pd.read_excel(path, header=None, engine="openpyxl")
    matrix = df.where(pd.notna(df), None).values.tolist()
    if not matrix:
        return [], [], "pandas+openpyxl"

    header_idx = find_header_row(matrix)
    headers = normalize_headers(matrix[header_idx])
    rows: List[Dict[str, Any]] = []
    for row in matrix[header_idx + 1 :]:
        if not row or all(v is None or str(v).strip() == "" for v in row):
            continue
        item: Dict[str, Any] = {}
        for i, h in enumerate(headers):
            if not h or i >= len(row):
                continue
            item[h] = row[i]
        rows.append(item)
    return headers, rows, "pandas+openpyxl"


def read_input(path: Path) -> Tuple[List[str], List[Dict[str, Any]], str]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return read_csv_matrix(path)

    if suffix in {".xlsx", ".xlsm"}:
        errors: List[str] = []
        try:
            import pandas  # noqa: F401

            return read_xlsx_pandas(path)
        except ImportError:
            errors.append("pandas 未安装")
        except Exception as exc:
            errors.append(f"pandas 读取失败: {exc}")

        try:
            return read_xlsx_openpyxl(path)
        except ImportError:
            errors.append("openpyxl 未安装")
        except Exception as exc:
            errors.append(f"openpyxl 读取失败: {exc}")

        msg = (
            f"无法读取 Excel: {path.name}\n"
            f"  详情: {'; '.join(errors)}\n"
            "  降级方案: 在小麦后台另存为 CSV，或用 --generate-sample 生成样例 CSV 验证流程。"
        )
        raise SystemExit(msg)

    if suffix == ".xls":
        raise SystemExit(
            f"不支持旧版 .xls: {path.name}。请另存为 .xlsx 或 .csv 后再预检。"
        )

    raise SystemExit(f"不支持的文件类型: {suffix}（支持 .csv / .xlsx / .xlsm）")


def parse_expire_date(value: Any) -> Optional[date]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text or text in {"-", "—", "无", "永久", "长期"}:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%Y年%m月%d日"):
        try:
            return datetime.strptime(text[:10], fmt).date()
        except ValueError:
            continue
    m = re.search(r"(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})", text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    return None


def build_normalized_row(
    raw: Dict[str, Any],
    column_map: Dict[str, str],
    fallback_campus: str,
    row_index: int,
) -> Dict[str, Any]:
    def get(field: str) -> Any:
        key = column_map.get(field, field)
        return raw.get(key)

    campus_raw = str(get("campus") or fallback_campus or "").strip()
    campus = normalize_campus(campus_raw) if campus_raw else fallback_campus

    purchased = parse_quantity(get("purchased_qty"))
    gifted = parse_quantity(get("gifted_qty")) or 0.0
    consumed = parse_quantity(get("consumed_qty"))
    transferred = parse_quantity(get("transferred_qty")) or 0.0
    sheet_remaining = parse_quantity(get("sheet_remaining_qty"))
    remaining_amount = parse_quantity(get("remaining_amount"))

    purchased_v = purchased if purchased is not None else 0.0
    consumed_v = consumed if consumed is not None else 0.0
    calculated = purchased_v + gifted - consumed_v + transferred

    expire_raw = get("expire_date")
    expire_parsed = parse_expire_date(expire_raw)

    phone_raw = str(get("phone") or "").strip()
    student_name = str(get("student_name") or "").strip()
    course_name = str(get("course_name") or "").strip()

    return {
        "_row_index": row_index,
        "campus": campus,
        "campus_raw": campus_raw,
        "student_name": student_name,
        "phone_masked": mask_phone(phone_raw),
        "class_names": str(get("class_names") or "").strip(),
        "course_name": course_name,
        "purchased_qty": purchased,
        "gifted_qty": gifted,
        "consumed_qty": consumed,
        "transferred_qty": transferred,
        "sheet_remaining_qty": sheet_remaining,
        "calculated_remaining_qty": calculated,
        "remaining_amount": remaining_amount,
        "expire_date": str(expire_raw or "").strip(),
        "expire_date_parsed": expire_parsed.isoformat() if expire_parsed else "",
    }


def run_checks(
    path: Path,
    headers: List[str],
    raw_rows: List[Dict[str, Any]],
    reader_mode: str,
) -> PreflightResult:
    result = PreflightResult(input_path=path, reader_mode=reader_mode)
    result.detected_campus = detect_campus_from_filename(path)
    result.column_map = resolve_column_map(headers)
    result.missing_required = missing_required_fields(result.column_map)

    if result.missing_required:
        labels = []
        for f in result.missing_required:
            labels.append("/".join(REQUIRED_COLUMN_GROUPS[f]))
        result.warnings.append(
            Warning(
                severity="error",
                category="必需列缺失",
                row_index=None,
                detail=f"缺少列: {', '.join(labels)}",
            )
        )

    # 过滤空学员行
    data_rows = [
        (i + 1, r)
        for i, r in enumerate(raw_rows)
        if str(r.get(result.column_map.get("student_name", "student_name"), r.get("student_name", ""))).strip()
    ]
    result.row_count = len(data_rows)

    normalized: List[Dict[str, Any]] = []
    for row_index, raw in data_rows:
        nrow = build_normalized_row(raw, result.column_map, result.detected_campus, row_index)
        normalized.append(nrow)

    result.normalized_rows = normalized

    if not normalized:
        result.warnings.append(
            Warning("warn", "数据为空", None, "未解析到有效数据行（学员姓名为空行已跳过）")
        )
        return result

    # 缺失率
    name_missing = sum(1 for r in normalized if not r["student_name"])
    phone_missing = sum(1 for r in normalized if not r["phone_masked"])
    result.name_missing_rate = round(name_missing / len(normalized) * 100, 2)
    result.phone_missing_rate = round(phone_missing / len(normalized) * 100, 2)

    if result.name_missing_rate > 0:
        result.warnings.append(
            Warning(
                "error",
                "学员姓名缺失",
                None,
                f"缺失率 {result.name_missing_rate}%（{name_missing}/{len(normalized)} 行）",
            )
        )
    if result.phone_missing_rate > 30:
        result.warnings.append(
            Warning(
                "warn",
                "手机号缺失",
                None,
                f"缺失率 {result.phone_missing_rate}%（{phone_missing}/{len(normalized)} 行）；导入不强制手机号，但核对学员身份会受影响",
            )
        )
    elif result.phone_missing_rate > 0:
        result.warnings.append(
            Warning(
                "info",
                "手机号缺失",
                None,
                f"缺失率 {result.phone_missing_rate}%（{phone_missing}/{len(normalized)} 行）",
            )
        )

    # 校区
    campus_values = Counter(r["campus"] or r["campus_raw"] or result.detected_campus for r in normalized)
    allowed = set(ALL_TEN_CAMPUSES) | set(EXPORT_EIGHT_CAMPUSES)
    for campus, cnt in campus_values.items():
        if not campus:
            result.warnings.append(
                Warning("warn", "校区未识别", None, f"{cnt} 行无校区；建议文件名含校区或表内加「校区」列")
            )
            continue
        norm = normalize_campus(campus)
        if norm not in allowed:
            result.warnings.append(
                Warning(
                    "error",
                    "校区不在白名单",
                    None,
                    f"「{campus}」出现 {cnt} 次；允许 10 校区或 8 课包导出校区",
                    value_hint=campus,
                )
            )
        elif norm not in EXPORT_EIGHT_CAMPUSES and norm in ALL_TEN_CAMPUSES:
            result.warnings.append(
                Warning(
                    "info",
                    "校区提示",
                    None,
                    f"「{norm}」属于经营 10 校区，但不在小麦课包常规 8 导出校区列表（若合并导出请忽略）",
                )
            )

    # 节数 / 有效期异常
    today = date.today()
    for r in normalized:
        ri = r["_row_index"]
        purchased = r["purchased_qty"]
        consumed = r["consumed_qty"]
        sheet_rem = r["sheet_remaining_qty"]
        calc_rem = r["calculated_remaining_qty"]
        gifted = r["gifted_qty"] or 0.0
        transferred = r["transferred_qty"] or 0.0

        total_in = (purchased or 0) + gifted + max(transferred, 0)

        if sheet_rem is not None and sheet_rem < -QTY_TOLERANCE:
            result.warnings.append(
                Warning("error", "剩余节数异常", ri, f"剩余数量={sheet_rem}", "sheet_remaining_qty")
            )
        if purchased is not None and consumed is not None and consumed - total_in > QTY_TOLERANCE:
            result.warnings.append(
                Warning(
                    "warn",
                    "节数逻辑异常",
                    ri,
                    f"消耗({consumed}) > 购买+赠送+退转({total_in})；学员={r['student_name']} 课包={r['course_name']}",
                )
            )
        if sheet_rem is not None and total_in > 0 and sheet_rem - total_in > QTY_TOLERANCE:
            result.warnings.append(
                Warning(
                    "warn",
                    "剩余节数偏高",
                    ri,
                    f"剩余数量({sheet_rem}) > 总购入({total_in})；学员={r['student_name']}",
                )
            )
        if sheet_rem is not None and abs(calc_rem - sheet_rem) > CALC_DIFF_THRESHOLD:
            result.warnings.append(
                Warning(
                    "info",
                    "核算差",
                    ri,
                    f"导出剩余={sheet_rem}，核算剩余(购+赠-消+退)={calc_rem:.2f}；学员={r['student_name']}（退转课包常见）",
                )
            )

        exp = parse_expire_date(r["expire_date"])
        if r["expire_date"] and exp is None:
            result.warnings.append(
                Warning("warn", "有效期格式", ri, f"无法解析: {r['expire_date']}", "expire_date")
            )
        elif exp and exp < today and (sheet_rem or 0) > QTY_TOLERANCE:
            result.warnings.append(
                Warning(
                    "warn",
                    "有效期已过期",
                    ri,
                    f"到期 {exp.isoformat()} 但仍有剩余 {sheet_rem} 节；学员={r['student_name']}",
                )
            )

    # 重复：学员 + 课包 + 校区
    dup_key = lambda r: (r["student_name"], r["course_name"], r["campus"] or result.detected_campus)
    groups: Dict[Tuple[str, str, str], List[int]] = defaultdict(list)
    for r in normalized:
        if r["student_name"] and r["course_name"]:
            groups[dup_key(r)].append(r["_row_index"])

    for key, indices in groups.items():
        if len(indices) > 1:
            result.duplicate_count += len(indices) - 1
            student, course, campus = key
            result.warnings.append(
                Warning(
                    "warn",
                    "重复组合",
                    indices[0],
                    f"学员={student} / 课包={course} / 校区={campus or '未指定'} 重复 {len(indices)} 次（行: {', '.join(map(str, indices))}）",
                )
            )

    return result


def write_warnings_csv(path: Path, warnings: List[Warning]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["severity", "category", "row_index", "field", "detail", "value_hint"],
        )
        writer.writeheader()
        for w in warnings:
            writer.writerow(
                {
                    "severity": w.severity,
                    "category": w.category,
                    "row_index": w.row_index if w.row_index is not None else "",
                    "field": w.field,
                    "detail": w.detail,
                    "value_hint": w.value_hint,
                }
            )


def write_normalized_preview(path: Path, rows: List[Dict[str, Any]]) -> None:
    fields = [
        "campus",
        "student_name",
        "phone_masked",
        "class_names",
        "course_name",
        "purchased_qty",
        "gifted_qty",
        "consumed_qty",
        "transferred_qty",
        "sheet_remaining_qty",
        "calculated_remaining_qty",
        "remaining_amount",
        "expire_date",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in fields})


def severity_counts(warnings: List[Warning]) -> Counter:
    return Counter(w.severity for w in warnings)


def render_html(result: PreflightResult, out_dir: Path) -> str:
    counts = severity_counts(result.warnings)
    error_n = counts.get("error", 0)
    warn_n = counts.get("warn", 0)
    info_n = counts.get("info", 0)
    status = "通过" if error_n == 0 else "未通过"
    status_color = "#16a34a" if error_n == 0 else "#dc2626"

    col_rows = ""
    for field, candidates in REQUIRED_COLUMN_GROUPS.items():
        found = result.column_map.get(field, "")
        ok = "✓" if found else "✗"
        col_rows += (
            f"<tr><td>{html.escape('/'.join(candidates))}</td>"
            f"<td>{html.escape(found or '—')}</td><td>{ok}</td></tr>"
        )

    warn_rows = ""
    for w in result.warnings[:500]:
        warn_rows += (
            f"<tr class='sev-{html.escape(w.severity)}'>"
            f"<td>{html.escape(w.severity)}</td>"
            f"<td>{html.escape(w.category)}</td>"
            f"<td>{w.row_index or ''}</td>"
            f"<td>{html.escape(w.detail)}</td></tr>"
        )
    if len(result.warnings) > 500:
        warn_rows += f"<tr><td colspan='4'>… 另有 {len(result.warnings) - 500} 条未展示</td></tr>"

    preview_rows = ""
    for r in result.normalized_rows[:30]:
        preview_rows += (
            "<tr>"
            f"<td>{html.escape(str(r.get('campus', '')))}</td>"
            f"<td>{html.escape(str(r.get('student_name', '')))}</td>"
            f"<td>{html.escape(str(r.get('phone_masked', '')))}</td>"
            f"<td>{html.escape(str(r.get('course_name', '')))}</td>"
            f"<td>{html.escape(str(r.get('sheet_remaining_qty', '')))}</td>"
            f"<td>{html.escape(str(r.get('expire_date', '')))}</td>"
            "</tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>小麦课包预检报告</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 24px; color: #1f2937; line-height: 1.5; }}
  h1 {{ font-size: 1.5rem; margin-bottom: 0.25rem; }}
  .meta {{ color: #6b7280; font-size: 0.9rem; margin-bottom: 1.5rem; }}
  .badge {{ display: inline-block; padding: 4px 12px; border-radius: 999px; color: #fff; font-weight: 600; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; margin: 1rem 0 1.5rem; }}
  .card {{ background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 12px; }}
  .card strong {{ display: block; font-size: 1.4rem; }}
  table {{ width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: 0.9rem; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 8px; text-align: left; vertical-align: top; }}
  th {{ background: #f3f4f6; }}
  .sev-error {{ background: #fef2f2; }}
  .sev-warn {{ background: #fffbeb; }}
  .sev-info {{ background: #f0f9ff; }}
  code {{ background: #f3f4f6; padding: 2px 6px; border-radius: 4px; }}
</style>
</head>
<body>
<h1>小麦课包 Excel 导入前预检</h1>
<p class="meta">
  输入: <code>{html.escape(str(result.input_path))}</code><br/>
  输出目录: <code>{html.escape(str(out_dir))}</code><br/>
  读取模式: {html.escape(result.reader_mode)} · 生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
</p>
<p><span class="badge" style="background:{status_color}">{status}</span>
  &nbsp; error {error_n} · warn {warn_n} · info {info_n}</p>

<div class="cards">
  <div class="card"><span>数据行</span><strong>{result.row_count}</strong></div>
  <div class="card"><span>文件名识别校区</span><strong>{html.escape(result.detected_campus or '—')}</strong></div>
  <div class="card"><span>姓名缺失率</span><strong>{result.name_missing_rate}%</strong></div>
  <div class="card"><span>手机号缺失率</span><strong>{result.phone_missing_rate}%</strong></div>
  <div class="card"><span>重复组合</span><strong>{result.duplicate_count}</strong></div>
</div>

<h2>必需列检查</h2>
<table>
<thead><tr><th>期望列（候选）</th><th>映射字段</th><th>状态</th></tr></thead>
<tbody>{col_rows}</tbody>
</table>

<h2>告警明细（前 500 条）</h2>
<table>
<thead><tr><th>级别</th><th>类别</th><th>行号</th><th>说明</th></tr></thead>
<tbody>{warn_rows or "<tr><td colspan='4'>无告警</td></tr>"}</tbody>
</table>

<h2>归一化预览（前 30 行，手机号已脱敏）</h2>
<table>
<thead><tr><th>校区</th><th>学员</th><th>手机尾号</th><th>课程</th><th>剩余节数</th><th>有效期</th></tr></thead>
<tbody>{preview_rows or "<tr><td colspan='6'>无数据</td></tr>"}</tbody>
</table>

<p class="meta">完整预览见 <code>normalized_preview.csv</code>；机器可读告警见 <code>warnings.csv</code>。本工具只读本地，不写生产、不上传。</p>
</body>
</html>"""


def write_report(result: PreflightResult, out_dir: Path) -> Dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "preflight_report.html"
    warnings_path = out_dir / "warnings.csv"
    preview_path = out_dir / "normalized_preview.csv"

    html_path.write_text(render_html(result, out_dir), encoding="utf-8")
    write_warnings_csv(warnings_path, result.warnings)
    write_normalized_preview(preview_path, result.normalized_rows)

    return {
        "html": html_path,
        "warnings": warnings_path,
        "preview": preview_path,
    }


def generate_sample_csv(path: Path) -> Path:
    """生成带典型问题的样例 CSV，便于离线验证。"""
    rows = [
        {
            "学员姓名": "张三",
            "手机号": "138****5678",
            "课程名称": "U8常规班",
            "购买数量": "16",
            "消耗数量": "4",
            "剩余数量": "12",
            "剩余课消金额": "2400",
            "有效期": "2026-12-31",
            "校区": "一中",
        },
        {
            "学员姓名": "李四",
            "手机号": "",
            "课程名称": "暑假集训",
            "购买数量": "8",
            "消耗数量": "10",
            "剩余数量": "0",
            "剩余课消金额": "0",
            "有效期": "2025-01-01",
            "校区": "一中校区",
        },
        {
            "学员姓名": "王五",
            "手机号": "139****1111",
            "课程名称": "U8常规班",
            "购买数量": "16",
            "消耗数量": "4",
            "剩余数量": "12",
            "剩余课消金额": "2400",
            "有效期": "2026-12-31",
            "校区": "一中校区",
        },
        {
            "学员姓名": "王五",
            "手机号": "139****2222",
            "课程名称": "U8常规班",
            "购买数量": "16",
            "消耗数量": "4",
            "剩余数量": "12",
            "剩余课消金额": "2400",
            "有效期": "2026-12-31",
            "校区": "一中校区",
        },
        {
            "学员姓名": "赵六",
            "手机号": "137****9999",
            "课程名称": "私教课",
            "购买数量": "4",
            "赠送数量": "2",
            "消耗数量": "1",
            "剩余数量": "6",
            "剩余课消金额": "1800",
            "有效期": "无效日期",
            "校区": "未知校区X",
        },
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "学员姓名",
        "手机号",
        "课程名称",
        "购买数量",
        "赠送数量",
        "消耗数量",
        "剩余数量",
        "剩余课消金额",
        "有效期",
        "校区",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="小麦课包 Excel/CSV 导入前预检器（只读本地）")
    parser.add_argument("--input", "-i", type=Path, help="输入 .xlsx / .csv 文件")
    parser.add_argument(
        "--out",
        "-o",
        type=Path,
        default=None,
        help=f"输出目录（默认 暂存/小麦课包预检_YYYYMMDD/）",
    )
    parser.add_argument(
        "--generate-sample",
        action="store_true",
        help="刷新 fixtures 样例 CSV 并自动跑预检",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="存在 error 级告警时 exit 2（默认：报告生成成功即 exit 0）",
    )
    args = parser.parse_args()

    out_dir = (args.out or default_out_dir()).expanduser()
    if not out_dir.is_absolute():
        out_dir = (WORKSPACE / out_dir).resolve()

    if args.generate_sample:
        generate_sample_csv(FIXTURE_SAMPLE)
        print(f"已刷新 fixture: {FIXTURE_SAMPLE}")
        input_path = FIXTURE_SAMPLE
    elif args.input:
        input_path = args.input.expanduser()
        if not input_path.is_absolute():
            input_path = (WORKSPACE / input_path).resolve()
        if not input_path.exists():
            raise SystemExit(f"输入文件不存在: {input_path}")
    elif FIXTURE_SAMPLE.exists():
        input_path = FIXTURE_SAMPLE
    else:
        parser.print_help()
        raise SystemExit("请指定 --input、--generate-sample，或放置 fixture sample_course_packages.csv")

    headers, raw_rows, reader_mode = read_input(input_path)
    result = run_checks(input_path, headers, raw_rows, reader_mode)
    outputs = write_report(result, out_dir)

    counts = severity_counts(result.warnings)
    print(f"\n预检完成 → {out_dir}")
    print(f"  行数: {result.row_count} | 读取: {reader_mode} | 校区(文件名): {result.detected_campus or '—'}")
    print(f"  告警: error={counts.get('error', 0)} warn={counts.get('warn', 0)} info={counts.get('info', 0)}")
    print(f"  姓名缺失率: {result.name_missing_rate}% | 手机缺失率: {result.phone_missing_rate}%")
    print(f"  报告: {outputs['html']}")
    print(f"  告警CSV: {outputs['warnings']}")
    print(f"  预览CSV: {outputs['preview']}")

    if args.strict and counts.get("error", 0) > 0:
        sys.exit(2)


if __name__ == "__main__":
    main()

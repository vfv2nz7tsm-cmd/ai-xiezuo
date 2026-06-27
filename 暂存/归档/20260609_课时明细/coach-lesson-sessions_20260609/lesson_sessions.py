"""教练课节明细 lesson_sessions：规范化、校验与课时费计算。"""
from __future__ import annotations

from typing import Any

LESSON_SESSIONS_START = "2026-06-01"
SETTLEMENT_FULL_THRESHOLD = 8
MAX_SCHEDULED_ATTENDANCE = 80

COACH_LEVEL_RATES = {
    "初级": 70,
    "中级": 80,
    "高级": 90,
    "primary": 70,
    "middle": 80,
    "senior": 90,
    "junior": 70,
    "intermediate": 80,
}

# 银川 8 校统一初级 70；吴忠校区初级 50（2026-06-09 老板确认）
CAMPUS_PRIMARY_RATES = {
    "wuzhong": 50,
    "yinchuan": 70,
}

STANDARD_COACH_LEVELS = frozenset(
    {"初级", "中级", "高级", "primary", "middle", "senior", "junior", "intermediate"}
)


def _campus_bucket(campus: str | None) -> str:
    c = (campus or "").strip()
    return "wuzhong" if "吴忠" in c else "yinchuan"


def is_intern_coach(coach_level: str | None, position: str | None = None) -> bool:
    level = (coach_level or "").strip()
    if level == "实习":
        return True
    pos = (position or "").strip()
    return "实习" in pos


def campus_level_rate(campus: str | None, coach_level: str | None) -> int | None:
    """按校区与职级返回全价基准单价（不含实习半价、不含课节人数半价）。"""
    level = (coach_level or "").strip()
    if level not in STANDARD_COACH_LEVELS:
        return None
    bucket = _campus_bucket(campus)
    if level in ("初级", "primary", "junior"):
        return CAMPUS_PRIMARY_RATES[bucket]
    return int(COACH_LEVEL_RATES[level])


def coach_level_unit_rate(
    coach_level: str | None,
    per_session_rate: int | float = 0,
    *,
    campus: str | None = None,
    position: str | None = None,
) -> int:
    """花名册生效课时单价：校区基准 + 实习半价；未映射职级走 per_session_rate。"""
    level = (coach_level or "").strip()
    intern = is_intern_coach(level, position)

    if level in STANDARD_COACH_LEVELS:
        base = campus_level_rate(campus, level)
        if base is None:
            base = int(COACH_LEVEL_RATES[level])
        try:
            explicit = int(per_session_rate or 0)
        except (TypeError, ValueError):
            explicit = 0
        if intern:
            if explicit > 0:
                return explicit
            return int(round(base * 0.5))
        if explicit > 0 and level in ("初级", "primary", "junior"):
            return explicit
        return int(base)

    if level == "实习":
        primary = campus_level_rate(campus, "初级") or CAMPUS_PRIMARY_RATES[_campus_bucket(campus)]
        try:
            explicit = int(per_session_rate or 0)
        except (TypeError, ValueError):
            explicit = 0
        if explicit > 0:
            return explicit
        return int(round(primary * 0.5))

    try:
        legacy = int(per_session_rate or 0)
    except (TypeError, ValueError):
        legacy = 0
    return legacy


def _int_clamp(value: Any, low: int, high: int) -> int:
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        num = 0
    return max(low, min(high, num))


def _clean_makeup_students(raw: Any) -> list[dict]:
    if not isinstance(raw, list):
        return []
    cleaned: list[dict] = []
    for item in raw:
        if isinstance(item, str):
            name = item.strip()
            if name:
                cleaned.append({"name": name, "from_class": ""})
            continue
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        if not name:
            continue
        cleaned.append(
            {
                "name": name,
                "from_class": str(item.get("from_class") or "").strip(),
            }
        )
    return cleaned


def normalize_lesson_session(raw: dict | None, session_no: int = 1) -> dict:
    raw = raw if isinstance(raw, dict) else {}
    scheduled = _int_clamp(raw.get("scheduled_attendance_count"), 0, MAX_SCHEDULED_ATTENDANCE)
    makeup_students = _clean_makeup_students(raw.get("makeup_students"))
    makeup_count = len(makeup_students)
    settlement_count = scheduled + makeup_count
    settlement_type = "full" if settlement_count >= SETTLEMENT_FULL_THRESHOLD else "half"
    return {
        "session_no": int(session_no),
        "class_name": str(raw.get("class_name") or "").strip(),
        "scheduled_attendance_count": scheduled,
        "makeup_students": makeup_students,
        "makeup_count": makeup_count,
        "settlement_count": settlement_count,
        "settlement_type": settlement_type,
        "note": str(raw.get("note") or "").strip(),
    }


def normalize_lesson_sessions(raw_sessions: Any, lessons: int | None = None) -> list[dict]:
    if raw_sessions is None:
        sessions: list[dict] = []
    elif isinstance(raw_sessions, list):
        sessions = [
            normalize_lesson_session(item, idx + 1)
            for idx, item in enumerate(raw_sessions)
            if isinstance(item, dict)
        ]
    else:
        sessions = []
    if lessons is not None and lessons > 0 and not sessions:
        sessions = [normalize_lesson_session({}, i + 1) for i in range(int(lessons))]
    for idx, item in enumerate(sessions, start=1):
        item["session_no"] = idx
    return sessions


def validate_coach_lesson_sessions(data: dict) -> str:
    if not isinstance(data, dict) or data.get("type") != "coach":
        return ""

    date = str(data.get("date") or "")[:10]
    try:
        lessons = int(round(float(data.get("lessons") or 0)))
    except (TypeError, ValueError):
        return "lessons 必须是整数"

    raw_sessions = data.get("lesson_sessions")
    if raw_sessions is not None and not isinstance(raw_sessions, list):
        return "lesson_sessions 必须是数组"

    sessions = normalize_lesson_sessions(raw_sessions, lessons if date >= LESSON_SESSIONS_START else None)
    data["lesson_sessions"] = sessions

    if date < LESSON_SESSIONS_START:
        return ""

    if lessons > 0 and not sessions:
        return "2026年6月起，有上课节数时必须填写课节明细"

    if lessons > 0:
        for idx, session in enumerate(sessions, start=1):
            if not session.get("class_name"):
                return f"课节明细第 {idx} 节：请填写班级/课程名"
            if session["scheduled_attendance_count"] < 0:
                return f"课节明细第 {idx} 节：排班实际出勤不能为负数"

    if lessons == 0 and sessions:
        data["lesson_sessions"] = []

    return ""


def prepare_coach_lesson_sessions(data: dict) -> str:
    """校验并写回规范化 lesson_sessions。"""
    return validate_coach_lesson_sessions(data)


def session_unit_fee(unit_rate: int | float, settlement_count: int) -> float:
    rate = float(unit_rate or 0)
    if rate <= 0:
        return 0.0
    coef = 1.0 if int(settlement_count or 0) >= SETTLEMENT_FULL_THRESHOLD else 0.5
    return round(rate * coef, 2)


def compute_session_fee_from_payload(payload: dict, unit_rate: int | float) -> float:
    total = 0.0
    for session in normalize_lesson_sessions(payload.get("lesson_sessions")):
        total += session_unit_fee(unit_rate, session.get("settlement_count", 0))
    return round(total, 2)


def summarize_lesson_sessions(payload: dict) -> dict:
    sessions = normalize_lesson_sessions(payload.get("lesson_sessions"))
    full_count = sum(1 for s in sessions if s.get("settlement_type") == "full")
    half_count = sum(1 for s in sessions if s.get("settlement_type") == "half")
    return {
        "session_count": len(sessions),
        "full_count": full_count,
        "half_count": half_count,
        "settlement_total": sum(int(s.get("settlement_count") or 0) for s in sessions),
    }


def aggregate_month_session_fee(rows: list, unit_rate: int | float, month: str) -> dict:
    """rows: iterable of payload dict 或带 payload_json 的 sqlite Row。"""
    import json

    prefix = f"{month}-"
    total_fee = 0.0
    session_count = 0
    full_count = 0
    half_count = 0
    for row in rows:
        payload = row
        if not isinstance(payload, dict):
            try:
                payload = json.loads(row["payload_json"] or "{}")
            except Exception:
                continue
        report_date = str(payload.get("date") or "")
        if report_date and not report_date.startswith(prefix):
            if isinstance(row, dict) and row.get("date") and not str(row.get("date")).startswith(prefix):
                continue
        fee = compute_session_fee_from_payload(payload, unit_rate)
        summary = summarize_lesson_sessions(payload)
        total_fee += fee
        session_count += summary["session_count"]
        full_count += summary["full_count"]
        half_count += summary["half_count"]
    return {
        "session_fee": round(total_fee, 2),
        "lesson_sessions_count": session_count,
        "full_session_count": full_count,
        "half_session_count": half_count,
    }

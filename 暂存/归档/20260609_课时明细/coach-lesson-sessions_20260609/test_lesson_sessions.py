#!/usr/bin/env python3
"""lesson_sessions 验收用例（改造方案 §验收）。"""
from lesson_sessions import (
    coach_level_unit_rate,
    compute_session_fee_from_payload,
    normalize_lesson_sessions,
    prepare_coach_lesson_sessions,
    session_unit_fee,
)


def test_normal_half():
    payload = {
        "type": "coach",
        "date": "2026-06-09",
        "lessons": 1,
        "lesson_sessions": [
            {
                "class_name": "U8",
                "scheduled_attendance_count": 7,
                "makeup_students": [],
            }
        ],
    }
    assert prepare_coach_lesson_sessions(payload) == ""
    assert session_unit_fee(70, 7) == 35.0
    assert compute_session_fee_from_payload(payload, 70) == 35.0


def test_merge_full():
    payload = {
        "type": "coach",
        "date": "2026-06-09",
        "lessons": 1,
        "lesson_sessions": [
            {
                "class_name": "U8",
                "scheduled_attendance_count": 7,
                "makeup_students": [{"name": "张三"}, {"name": "李四"}],
            }
        ],
    }
    assert prepare_coach_lesson_sessions(payload) == ""
    assert payload["lesson_sessions"][0]["settlement_count"] == 9
    assert payload["lesson_sessions"][0]["settlement_type"] == "full"
    assert compute_session_fee_from_payload(payload, 70) == 70.0


def test_multi_mixed():
    payload = {
        "type": "coach",
        "date": "2026-06-09",
        "lessons": 2,
        "lesson_sessions": [
            {"class_name": "A", "scheduled_attendance_count": 6},
            {"class_name": "B", "scheduled_attendance_count": 10},
        ],
    }
    assert prepare_coach_lesson_sessions(payload) == ""
    assert compute_session_fee_from_payload(payload, 80) == 120.0


def test_senior_full():
    payload = {
        "type": "coach",
        "date": "2026-06-09",
        "lessons": 1,
        "lesson_sessions": [{"class_name": "U10", "scheduled_attendance_count": 8}],
    }
    assert prepare_coach_lesson_sessions(payload) == ""
    assert compute_session_fee_from_payload(payload, 90) == 90.0


def test_missing_sessions_blocked():
    data = {"type": "coach", "date": "2026-06-09", "lessons": 1}
    err = prepare_coach_lesson_sessions(data)
    assert "课节明细" in err


def test_may_optional():
    data = {"type": "coach", "date": "2026-05-30", "lessons": 2}
    assert prepare_coach_lesson_sessions(data) == ""


def test_coach_level_mapping():
    assert coach_level_unit_rate("中级", 70) == 80
    assert coach_level_unit_rate("", 75) == 75


def test_wuzhong_primary():
    assert coach_level_unit_rate("初级", 50, campus="吴忠校区", position="教练") == 50


def test_yinchuan_intern():
    assert coach_level_unit_rate("实习", 35, campus="一中校区") == 35
    assert coach_level_unit_rate("实习", 0, campus="阅海校区") == 35
    assert coach_level_unit_rate("初级", 0, campus="一中校区", position="实习生") == 35


def test_wuzhong_intern():
    assert coach_level_unit_rate("实习", 25, campus="吴忠校区") == 25
    assert coach_level_unit_rate("实习", 0, campus="吴忠校区") == 25


def test_primary_coach_explicit():
    assert coach_level_unit_rate("初级", 70, campus="一中校区", position="初级教练") == 70
    assert coach_level_unit_rate("初级", 60, campus="中海环宇校区", position="体适能初级教练") == 60


if __name__ == "__main__":
    tests = [
        test_normal_half,
        test_merge_full,
        test_multi_mixed,
        test_senior_full,
        test_missing_sessions_blocked,
        test_may_optional,
        test_coach_level_mapping,
        test_wuzhong_primary,
        test_yinchuan_intern,
        test_wuzhong_intern,
        test_primary_coach_explicit,
    ]
    for fn in tests:
        fn()
        print(f"OK {fn.__name__}")
    print("ALL PASSED")

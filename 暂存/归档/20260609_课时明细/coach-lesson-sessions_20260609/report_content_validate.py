"""日报内容质量校验。"""
from __future__ import annotations


def validate_report_content(data: dict) -> str:
    if not isinstance(data, dict):
        return "提交内容必须是 JSON 对象"
    if data.get("type") == "coach":
        from lesson_sessions import prepare_coach_lesson_sessions

        return prepare_coach_lesson_sessions(data)
    return ""

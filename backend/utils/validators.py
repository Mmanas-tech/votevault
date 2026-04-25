import re

STUDENT_ID_PATTERN = re.compile(r"^[A-Z]{2,4}-\d{2}-\d{3,6}$")


def validate_student_id(student_id: str) -> bool:
    return bool(STUDENT_ID_PATTERN.fullmatch(student_id.strip().upper()))


def sanitize_text(value: str) -> str:
    cleaned = re.sub(r"[<>]", "", value)
    return re.sub(r"\s+", " ", cleaned).strip()

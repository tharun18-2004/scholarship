import json
from datetime import date, datetime

DEFAULT_APPLICATION_DOCUMENTS = [
    "Transcript",
    "Resume/CV",
    "Statement Of Purpose",
    "Recommendation Letter",
    "Income Certificate",
    "Passport/ID",
]


def deadline_status(deadline_iso: str) -> str:
    if deadline_iso == "Unknown":
        return "Unknown"
    try:
        deadline_date = datetime.strptime(deadline_iso, "%Y-%m-%d").date()
    except ValueError:
        return "Unknown"
    delta_days = (deadline_date - date.today()).days
    if delta_days < 0:
        return "Passed"
    if delta_days <= 14:
        return "Urgent"
    return "Upcoming"


def deadline_sort_key(deadline_iso: str) -> tuple[int, date]:
    if deadline_iso == "Unknown":
        return (2, date.max)
    try:
        parsed = datetime.strptime(deadline_iso, "%Y-%m-%d").date()
    except ValueError:
        return (2, date.max)
    if parsed < date.today():
        return (1, parsed)
    return (0, parsed)


def days_until_deadline(deadline_iso: str):
    if deadline_iso == "Unknown":
        return None
    try:
        parsed = datetime.strptime(deadline_iso, "%Y-%m-%d").date()
    except ValueError:
        return None
    return (parsed - date.today()).days


def parse_document_status(raw_value: str | dict | None) -> dict[str, bool]:
    if isinstance(raw_value, dict):
        return {str(key): bool(value) for key, value in raw_value.items()}
    if not raw_value:
        return {name: False for name in DEFAULT_APPLICATION_DOCUMENTS}
    try:
        loaded = json.loads(raw_value)
        if isinstance(loaded, dict):
            parsed = {str(key): bool(value) for key, value in loaded.items()}
            for name in DEFAULT_APPLICATION_DOCUMENTS:
                parsed.setdefault(name, False)
            return parsed
    except json.JSONDecodeError:
        pass
    return {name: False for name in DEFAULT_APPLICATION_DOCUMENTS}


def serialize_document_status(document_status: dict[str, bool]) -> str:
    return json.dumps(document_status, ensure_ascii=True, sort_keys=True)


def application_progress(document_status: dict[str, bool]) -> int:
    if not document_status:
        return 0
    completed = sum(1 for value in document_status.values() if value)
    return int((completed / len(document_status)) * 100)


def build_tracker_export_rows(items: list[dict]) -> list[dict]:
    rows = []
    for item in items:
        deadline_iso = item.get("deadline_iso", "Unknown")
        days_left = days_until_deadline(deadline_iso)
        document_status = parse_document_status(item.get("document_status"))
        rows.append(
            {
                "student_name": item.get("student_name", ""),
                "scholarship": item.get("scholarship", ""),
                "source_name": item.get("source_name", ""),
                "deadline": item.get("deadline", "Deadline not found"),
                "deadline_iso": deadline_iso,
                "deadline_status": deadline_status(deadline_iso),
                "days_left": days_left if days_left is not None else "Unknown",
                "status": item.get("status", "Upcoming"),
                "application_stage": item.get("application_stage", "Not Started"),
                "document_progress": application_progress(document_status),
                "submitted_on": item.get("submitted_on", ""),
                "url": item.get("url", ""),
            }
        )
    return sorted(
        rows,
        key=lambda item: (
            item["status"] == "Applied",
            deadline_sort_key(item["deadline_iso"]),
            item["student_name"].lower(),
        ),
    )


def build_reminder_rows(items: list[dict], max_days: int) -> list[dict]:
    reminders = []
    for item in build_tracker_export_rows(items):
        if item["status"] == "Applied":
            continue
        if isinstance(item["days_left"], int) and 0 <= item["days_left"] <= max_days:
            reminders.append(item)
    return reminders


def build_calendar_rows(items: list[dict]) -> list[dict]:
    rows = []
    for item in build_tracker_export_rows(items):
        if item["deadline_iso"] == "Unknown" or item["status"] == "Applied":
            continue
        rows.append(
            {
                "date": item["deadline_iso"],
                "student_name": item["student_name"],
                "scholarship": item["scholarship"],
                "status": item["deadline_status"],
                "days_left": item["days_left"],
                "source_name": item["source_name"],
                "url": item["url"],
            }
        )
    return rows


def build_monthly_summary_rows(items: list[dict]) -> list[dict]:
    monthly = {}
    for item in build_tracker_export_rows(items):
        deadline_iso = item["deadline_iso"]
        if deadline_iso == "Unknown":
            continue
        month_key = deadline_iso[:7]
        monthly.setdefault(
            month_key,
            {"month": month_key, "total_deadlines": 0, "upcoming": 0, "urgent": 0, "passed": 0, "applied": 0},
        )
        monthly[month_key]["total_deadlines"] += 1
        if item["status"] == "Applied":
            monthly[month_key]["applied"] += 1
        elif item["deadline_status"] == "Urgent":
            monthly[month_key]["urgent"] += 1
        elif item["deadline_status"] == "Upcoming":
            monthly[month_key]["upcoming"] += 1
        elif item["deadline_status"] == "Passed":
            monthly[month_key]["passed"] += 1
    return [monthly[key] for key in sorted(monthly.keys())]


def build_application_pipeline_rows(items: list[dict]) -> list[dict]:
    summary = {
        "Not Started": 0,
        "Preparing Documents": 0,
        "Ready To Apply": 0,
        "Submitted": 0,
    }
    for item in items:
        stage = item.get("application_stage", "Not Started")
        if stage not in summary:
            summary[stage] = 0
        summary[stage] += 1
    return [{"application_stage": key, "count": value} for key, value in summary.items()]


def generate_reminder_message(item: dict, channel: str) -> str:
    student_name = item.get("student_name", "Student")
    scholarship = item.get("scholarship", "Scholarship")
    deadline = item.get("deadline", "the listed deadline")
    days_left = item.get("days_left", "Unknown")
    source_name = item.get("source_name", "the scholarship source")
    url = item.get("url", "")
    urgency_text = f"{days_left} day{'s' if days_left != 1 else ''} left" if isinstance(days_left, int) else "deadline approaching"
    if channel == "Email":
        return (
            f"Subject: Reminder - {scholarship} deadline\n\n"
            f"Hello {student_name},\n\n"
            f"This is a reminder that the application deadline for {scholarship} is {deadline}. "
            f"There are {urgency_text}. Please review the requirements and complete your application as soon as possible.\n\n"
            f"Source: {source_name}\nLink: {url}\n\nBest regards,\nScholarship Tracker"
        )
    if channel == "WhatsApp":
        return f"Reminder for {student_name}: {scholarship} deadline is {deadline} ({urgency_text}). Check details here: {url}"
    return f"Reminder: {student_name} has {urgency_text} to apply for {scholarship}. Deadline: {deadline}. Source: {source_name}. Link: {url}"

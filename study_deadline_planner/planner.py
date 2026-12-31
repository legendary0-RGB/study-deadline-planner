"""Task validation, deadline calculation, sorting and summary logic."""

from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
from typing import Any


PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


@dataclass(frozen=True)
class Task:
    title: str
    course: str
    deadline: date
    priority: str
    completed: bool = False

    def days_left(self, today: date) -> int:
        return (self.deadline - today).days

    def status(self, today: date) -> str:
        if self.completed:
            return "DONE"
        days = self.days_left(today)
        if days < 0:
            return "OVERDUE"
        if days == 0:
            return "DUE TODAY"
        return "UPCOMING"


def parse_date(value: Any, field: str) -> date:
    """Accept only a calendar date written in YYYY-MM-DD form."""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a YYYY-MM-DD date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{field} must be a valid YYYY-MM-DD date") from None
    if parsed.isoformat() != value:
        raise ValueError(f"{field} must be a YYYY-MM-DD date")
    return parsed


def _required_text(data: dict, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def parse_task(data: Any) -> Task:
    """Validate one JSON task and convert it to a Task."""
    if not isinstance(data, dict):
        raise ValueError("each task must be an object")
    title = _required_text(data, "title")
    course = _required_text(data, "course")
    deadline = parse_date(data.get("deadline"), "deadline")
    priority = data.get("priority")
    if not isinstance(priority, str) or priority not in PRIORITY_ORDER:
        raise ValueError("priority must be high, medium or low")
    completed = data.get("completed", False)
    if not isinstance(completed, bool):
        raise ValueError("completed must be true or false")
    return Task(title, course, deadline, priority, completed)


def load_tasks(path: Path) -> list[Task]:
    """Read a UTF-8 JSON array, reporting which record has invalid data."""
    with path.open(encoding="utf-8") as source:
        data = json.load(source)
    if not isinstance(data, list):
        raise ValueError("task file must contain a JSON array")
    tasks = []
    for index, record in enumerate(data, start=1):
        try:
            tasks.append(parse_task(record))
        except ValueError as error:
            raise ValueError(f"task {index}: {error}") from error
    return tasks


def filter_tasks(tasks: list[Task], course: str | None = None) -> list[Task]:
    if course is None:
        return list(tasks)
    return [task for task in tasks if task.course.casefold() == course.casefold()]


def rank_tasks(tasks: list[Task], include_completed: bool = False) -> list[Task]:
    """Show pending tasks first, earliest deadlines first, high priorities first."""
    visible = [task for task in tasks if include_completed or not task.completed]
    return sorted(
        visible,
        key=lambda task: (
            task.completed,
            task.deadline,
            PRIORITY_ORDER[task.priority],
            task.title.casefold(),
        ),
    )


def summarize(tasks: list[Task], today: date) -> dict[str, int]:
    counts = {"OVERDUE": 0, "DUE TODAY": 0, "UPCOMING": 0, "DONE": 0}
    for task in tasks:
        counts[task.status(today)] += 1
    return counts

"""Command-line interface for the planner."""

import argparse
from datetime import date
from pathlib import Path
import sys
from typing import Sequence

from .planner import filter_tasks, load_tasks, parse_date, rank_tasks, summarize


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prioritize course assignment deadlines.")
    parser.add_argument("task_file", type=Path, help="Path to a UTF-8 JSON task file")
    parser.add_argument("--today", help="Reference date (YYYY-MM-DD); default: local date")
    parser.add_argument("--course", help="Show tasks from one course (case insensitive)")
    parser.add_argument("--include-completed", action="store_true", help="Also list completed tasks")
    args = parser.parse_args(argv)

    try:
        today = parse_date(args.today, "today") if args.today is not None else date.today()
        tasks = filter_tasks(load_tasks(args.task_file), args.course)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    counts = summarize(tasks, today)
    print(f"Study Deadline Planner | {today.isoformat()}")
    print(f"Course: {args.course if args.course is not None else 'All'}")
    print(f"Total: {len(tasks)} | Overdue: {counts['OVERDUE']} | Due today: {counts['DUE TODAY']}")
    print(f"Upcoming: {counts['UPCOMING']} | Completed: {counts['DONE']}")
    print()

    visible = rank_tasks(tasks, args.include_completed)
    if not visible:
        print("No tasks to display.")
        return 0

    for index, task in enumerate(visible, start=1):
        state = task.status(today)
        print(f"{index}. [{state}] {task.title} ({task.course})")
        print(f"   Deadline: {task.deadline.isoformat()} | Days left: {task.days_left(today):+d} | Priority: {task.priority}")
    return 0

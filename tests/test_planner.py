import contextlib
from datetime import date
import io
from pathlib import Path
import tempfile
import unittest

from study_deadline_planner.cli import main
from study_deadline_planner.planner import (
    filter_tasks,
    load_tasks,
    parse_task,
    rank_tasks,
    summarize,
)


FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "tasks.json"
TODAY = date(2027, 1, 4)


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.tasks = load_tasks(FIXTURE)

    def test_load_fixture(self):
        self.assertEqual(len(self.tasks), 5)
        self.assertEqual(self.tasks[0].deadline, date(2027, 1, 2))

    def test_deadline_status_and_days(self):
        self.assertEqual(self.tasks[0].status(TODAY), "OVERDUE")
        self.assertEqual(self.tasks[0].days_left(TODAY), -2)
        self.assertEqual(self.tasks[1].status(TODAY), "DUE TODAY")
        self.assertEqual(self.tasks[3].status(TODAY), "UPCOMING")
        self.assertEqual(self.tasks[4].status(TODAY), "DONE")

    def test_rank_by_deadline_then_priority(self):
        ranked = rank_tasks(list(reversed(self.tasks)))
        self.assertEqual([task.title for task in ranked], [
            "Reading summary", "Lab report", "Review notes", "Practice exercises"
        ])

    def test_course_filter_is_case_insensitive(self):
        selected = filter_tasks(self.tasks, "open source")
        self.assertEqual(len(selected), 3)
        self.assertTrue(all(task.course == "Open Source" for task in selected))
        self.assertEqual(filter_tasks(self.tasks, "Missing course"), [])

    def test_completed_visibility(self):
        self.assertFalse(any(task.completed for task in rank_tasks(self.tasks)))
        ranked = rank_tasks(self.tasks, include_completed=True)
        self.assertEqual(len(ranked), 5)
        self.assertTrue(ranked[-1].completed)

    def test_summary_counts_all_selected_tasks(self):
        self.assertEqual(summarize(self.tasks, TODAY), {
            "OVERDUE": 1, "DUE TODAY": 2, "UPCOMING": 1, "DONE": 1
        })

    def test_invalid_task_fields(self):
        base = {"title": "Task", "course": "Course", "deadline": "2027-01-04", "priority": "high"}
        for field, value in [("title", ""), ("course", None), ("deadline", "2027-02-30"),
                             ("priority", "urgent"), ("completed", "false")]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                parse_task({**base, field: value})

    def test_invalid_input_record_identifies_index(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text('[{"title": ""}]', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "task 1: title"):
                load_tasks(path)


class CliTests(unittest.TestCase):
    def test_demo_output(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([str(FIXTURE), "--today", "2027-01-04"])
        self.assertEqual(code, 0)
        self.assertIn("Total: 5 | Overdue: 1 | Due today: 2", stdout.getvalue())
        self.assertIn("[OVERDUE] Reading summary", stdout.getvalue())
        self.assertNotIn("Git setup", stdout.getvalue())

    def test_filter_and_show_completed(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([str(FIXTURE), "--today", "2027-01-04", "--course", "Open Source", "--include-completed"])
        self.assertEqual(code, 0)
        self.assertIn("[DONE] Git setup", stdout.getvalue())
        self.assertNotIn("Lab report", stdout.getvalue())

    def test_invalid_date_reports_failure(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = main([str(FIXTURE), "--today", "2027-02-30"])
        self.assertEqual(code, 2)
        self.assertIn("Error: today", stderr.getvalue())

    def test_missing_file_reports_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = main([str(Path(directory) / "missing.json"), "--today", "2027-01-04"])
        self.assertEqual(code, 2)
        self.assertIn("Error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

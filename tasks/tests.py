from datetime import date, timedelta

# Create your tests here.
from django.test import TestCase

from .scoring import calculate_task_score


class ScoringTests(TestCase):
    def test_overdue_task_gets_high_score(self):
        task = {
            "title": "Old task",
            "due_date": (date.today() - timedelta(days=2)).isoformat(),
            "importance": 5,
            "estimated_hours": 2,
            "dependencies": [],
        }
        score = calculate_task_score(task)
        self.assertGreaterEqual(score, 90)  # should be high

    def test_quick_high_importance_beats_big_low_importance(self):
        quick = {
            "title": "Quick important",
            "due_date": (date.today() + timedelta(days=3)).isoformat(),
            "importance": 9,
            "estimated_hours": 1,
            "dependencies": [],
        }
        big = {
            "title": "Big not important",
            "due_date": (date.today() + timedelta(days=3)).isoformat(),
            "importance": 3,
            "estimated_hours": 6,
            "dependencies": [],
        }
        score_quick = calculate_task_score(quick)
        score_big = calculate_task_score(big)
        self.assertGreater(score_quick, score_big)

    def test_task_with_dependencies_has_lower_score(self):
        base = {
            "title": "Blocked task",
            "due_date": (date.today() + timedelta(days=5)).isoformat(),
            "importance": 7,
            "estimated_hours": 3,
            "dependencies": [1, 2],  # depends on others
        }
        no_deps = {
            "title": "Free task",
            "due_date": (date.today() + timedelta(days=5)).isoformat(),
            "importance": 7,
            "estimated_hours": 3,
            "dependencies": [],
        }
        s_blocked = calculate_task_score(base)
        s_free = calculate_task_score(no_deps)
        self.assertLess(s_blocked, s_free)

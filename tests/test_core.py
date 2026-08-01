from pathlib import Path

from paltaplanner.database import Database
from paltaplanner.services.gamification import calculate_level


def test_level_progression():
    assert calculate_level(0).level == 1
    assert calculate_level(99).level == 1
    assert calculate_level(100).level == 2
    assert calculate_level(250).level == 3


def test_task_goal_xp_flow(tmp_path: Path):
    db = Database(tmp_path / "test.db")
    goal_id = db.add_goal(
        title="Meta",
        description="",
        period="Mes",
        category="Estudios",
        start_date="2026-07-01",
        end_date="2026-07-31",
    )
    task_id = db.add_task(
        title="Estudiar",
        description="",
        category="Estudios",
        due_date="2026-07-23",
        due_time="10:00",
        points=20,
        goal_id=goal_id,
    )
    assert db.total_xp() == 0
    assert db.list_goals()[0]["progress"] == 0

    assert db.set_task_completed(task_id, True) == 20
    assert db.total_xp() == 20
    assert db.list_goals()[0]["progress"] == 100

    assert db.set_task_completed(task_id, False) == -20
    assert db.total_xp() == 0
    assert db.list_goals()[0]["progress"] == 0

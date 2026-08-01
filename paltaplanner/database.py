from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterator

from .config import DATABASE_PATH, ensure_data_dir, migrate_legacy_database


class Database:
    """Small SQLite repository used by all application pages."""

    def __init__(self, path: Path | str = DATABASE_PATH) -> None:
        self.path = Path(path)
        ensure_data_dir()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        migrate_legacy_database()
        self.initialize()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connection() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    total_xp INTEGER NOT NULL DEFAULT 0
                );


                CREATE TABLE IF NOT EXISTS goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    period TEXT NOT NULL CHECK(period IN ('Semana', 'Mes', 'Año')),
                    category TEXT NOT NULL DEFAULT 'General',
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    category TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    due_time TEXT NOT NULL DEFAULT '',
                    points INTEGER NOT NULL DEFAULT 10 CHECK(points >= 0),
                    completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0, 1)),
                    goal_id INTEGER,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    completed_at TEXT,
                    FOREIGN KEY(goal_id) REFERENCES goals(id) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL CHECK(kind IN ('Ingreso', 'Gasto')),
                    category TEXT NOT NULL,
                    amount REAL NOT NULL CHECK(amount >= 0),
                    description TEXT NOT NULL DEFAULT '',
                    tx_date TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                """
            )
            self._ensure_compatible_columns(db)
            db.executescript(
                """
                CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
                CREATE INDEX IF NOT EXISTS idx_tasks_category ON tasks(category);
                CREATE INDEX IF NOT EXISTS idx_tasks_goal_id ON tasks(goal_id);
                CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(tx_date);
                """
            )

    @staticmethod
    def _columns(db: sqlite3.Connection, table: str) -> set[str]:
        return {str(row["name"]) for row in db.execute(f"PRAGMA table_info({table})").fetchall()}

    def _ensure_compatible_columns(self, db: sqlite3.Connection) -> None:
        """Add fields introduced by newer PaltaPlanner versions.

        SQLite's ``CREATE TABLE IF NOT EXISTS`` does not add new columns to an
        existing table. These small migrations let users keep data created by
        earlier OrganizaXP/PaltaPlanner prototypes.
        """
        task_columns = self._columns(db, "tasks")
        task_additions = {
            "description": "TEXT NOT NULL DEFAULT ''",
            "category": "TEXT NOT NULL DEFAULT 'Proyecto personal'",
            "due_date": "TEXT NOT NULL DEFAULT ''",
            "due_time": "TEXT NOT NULL DEFAULT ''",
            "points": "INTEGER NOT NULL DEFAULT 10",
            "completed": "INTEGER NOT NULL DEFAULT 0",
            "goal_id": "INTEGER",
            "created_at": "TEXT NOT NULL DEFAULT ''",
            "completed_at": "TEXT",
        }
        for column, definition in task_additions.items():
            if column not in task_columns:
                db.execute(f"ALTER TABLE tasks ADD COLUMN {column} {definition}")

        goal_columns = self._columns(db, "goals")
        goal_additions = {
            "description": "TEXT NOT NULL DEFAULT ''",
            "period": "TEXT NOT NULL DEFAULT 'Mes'",
            "category": "TEXT NOT NULL DEFAULT 'General'",
            "start_date": "TEXT NOT NULL DEFAULT ''",
            "end_date": "TEXT NOT NULL DEFAULT ''",
            "created_at": "TEXT NOT NULL DEFAULT ''",
        }
        for column, definition in goal_additions.items():
            if column not in goal_columns:
                db.execute(f"ALTER TABLE goals ADD COLUMN {column} {definition}")

        tx_columns = self._columns(db, "transactions")
        tx_additions = {
            "kind": "TEXT NOT NULL DEFAULT 'Gasto'",
            "category": "TEXT NOT NULL DEFAULT 'Otro'",
            "amount": "REAL NOT NULL DEFAULT 0",
            "description": "TEXT NOT NULL DEFAULT ''",
            "tx_date": "TEXT NOT NULL DEFAULT ''",
            "created_at": "TEXT NOT NULL DEFAULT ''",
        }
        for column, definition in tx_additions.items():
            if column not in tx_columns:
                db.execute(f"ALTER TABLE transactions ADD COLUMN {column} {definition}")

        profile_columns = self._columns(db, "profile")
        if "total_xp" not in profile_columns:
            db.execute("ALTER TABLE profile ADD COLUMN total_xp INTEGER NOT NULL DEFAULT 0")
        db.execute("INSERT OR IGNORE INTO profile(id, total_xp) VALUES(1, 0)")

    # ---------- Tasks ----------
    def list_tasks(
        self,
        *,
        selected_date: str | None = None,
        category: str | None = None,
        include_all_dates: bool = False,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []

        if selected_date and not include_all_dates:
            clauses.append("t.due_date = ?")
            params.append(selected_date)
        if category and category != "Todas":
            clauses.append("t.category = ?")
            params.append(category)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        query = f"""
            SELECT t.*, g.title AS goal_title
            FROM tasks t
            LEFT JOIN goals g ON g.id = t.goal_id
            {where}
            ORDER BY t.completed ASC, t.due_date ASC,
                     CASE WHEN t.due_time = '' THEN '99:99' ELSE t.due_time END ASC,
                     t.id DESC
        """
        with self.connection() as db:
            return [dict(row) for row in db.execute(query, params).fetchall()]

    def list_tasks_range(
        self,
        *,
        start_date: str,
        end_date: str,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        clauses = ["t.due_date BETWEEN ? AND ?"]
        params: list[Any] = [start_date, end_date]
        if category and category != "Todas":
            clauses.append("t.category = ?")
            params.append(category)
        query = f"""
            SELECT t.*, g.title AS goal_title
            FROM tasks t
            LEFT JOIN goals g ON g.id = t.goal_id
            WHERE {' AND '.join(clauses)}
            ORDER BY t.completed ASC, t.due_date ASC,
                     CASE WHEN t.due_time = '' THEN '99:99' ELSE t.due_time END ASC,
                     t.id DESC
        """
        with self.connection() as db:
            return [dict(row) for row in db.execute(query, params).fetchall()]

    def add_task(
        self,
        *,
        title: str,
        description: str,
        category: str,
        due_date: str,
        due_time: str,
        points: int,
        goal_id: int | None,
    ) -> int:
        with self.connection() as db:
            cursor = db.execute(
                """
                INSERT INTO tasks(title, description, category, due_date, due_time, points, goal_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (title.strip(), description.strip(), category, due_date, due_time, points, goal_id),
            )
            return int(cursor.lastrowid)

    def update_task(
        self,
        task_id: int,
        *,
        title: str,
        description: str,
        category: str,
        due_date: str,
        due_time: str,
        points: int,
        goal_id: int | None,
    ) -> None:
        with self.connection() as db:
            old = db.execute("SELECT completed, points FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if not old:
                return

            old_points = int(old["points"])
            is_completed = bool(old["completed"])
            db.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, category = ?, due_date = ?,
                    due_time = ?, points = ?, goal_id = ?
                WHERE id = ?
                """,
                (title.strip(), description.strip(), category, due_date, due_time, points, goal_id, task_id),
            )

            # Completed tasks already awarded XP. Keep the total consistent if
            # their point value is edited later.
            if is_completed and old_points != points:
                delta = int(points) - old_points
                db.execute(
                    "UPDATE profile SET total_xp = MAX(0, total_xp + ?) WHERE id = 1",
                    (delta,),
                )

    def delete_task(self, task_id: int) -> None:
        with self.connection() as db:
            task = db.execute("SELECT completed, points FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if not task:
                return
            if task["completed"]:
                db.execute(
                    "UPDATE profile SET total_xp = MAX(0, total_xp - ?) WHERE id = 1",
                    (int(task["points"]),),
                )
            db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    def set_task_completed(self, task_id: int, completed: bool) -> int:
        """Toggle completion and return the XP delta applied."""
        with self.connection() as db:
            task = db.execute("SELECT completed, points FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if not task:
                return 0

            was_completed = bool(task["completed"])
            if was_completed == completed:
                return 0

            points = int(task["points"])
            delta = points if completed else -points
            completed_at = datetime.now().isoformat(timespec="seconds") if completed else None
            db.execute(
                "UPDATE tasks SET completed = ?, completed_at = ? WHERE id = ?",
                (1 if completed else 0, completed_at, task_id),
            )
            db.execute(
                "UPDATE profile SET total_xp = MAX(0, total_xp + ?) WHERE id = 1",
                (delta,),
            )
            return delta

    def get_task(self, task_id: int) -> dict[str, Any] | None:
        with self.connection() as db:
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            return dict(row) if row else None

    def update_task_description(
        self,
        task_id: int,
        description: str,
    ) -> None:


        with self.connection() as db:
            db.execute(
                """
                UPDATE tasks
                SET description = ?
                WHERE id = ?
                """,
                (
                    description.strip(),
                    task_id,
                ),
            )

    def today_summary(self) -> dict[str, int]:
        today = date.today().isoformat()
        with self.connection() as db:
            row = db.execute(
                """
                SELECT COUNT(*) AS total,
                       COALESCE(SUM(completed), 0) AS completed,
                       COALESCE(SUM(CASE WHEN completed = 0 THEN points ELSE 0 END), 0) AS pending_xp
                FROM tasks WHERE due_date = ?
                """,
                (today,),
            ).fetchone()
            return dict(row)

    def upcoming_tasks(self, limit: int = 7) -> list[dict[str, Any]]:
        with self.connection() as db:
            rows = db.execute(
                """
                SELECT t.*, g.title AS goal_title
                FROM tasks t
                LEFT JOIN goals g ON g.id = t.goal_id
                WHERE t.completed = 0 AND t.due_date >= ?
                ORDER BY t.due_date,
                         CASE WHEN t.due_time = '' THEN '99:99' ELSE t.due_time END
                LIMIT ?
                """,
                (date.today().isoformat(), limit),
            ).fetchall()
            return [dict(row) for row in rows]

    # ---------- Goals ----------
    def list_goals(self) -> list[dict[str, Any]]:
        with self.connection() as db:
            rows = db.execute(
                """
                SELECT g.*,
                       COUNT(t.id) AS task_count,
                       COALESCE(SUM(t.completed), 0) AS completed_count,
                       CASE
                         WHEN COUNT(t.id) = 0 THEN 0
                         ELSE ROUND(100.0 * SUM(t.completed) / COUNT(t.id))
                       END AS progress
                FROM goals g
                LEFT JOIN tasks t ON t.goal_id = g.id
                GROUP BY g.id
                ORDER BY
                  CASE g.period WHEN 'Semana' THEN 1 WHEN 'Mes' THEN 2 ELSE 3 END,
                  g.end_date ASC,
                  g.id DESC
                """
            ).fetchall()
            return [dict(row) for row in rows]

    def goal_choices(self) -> list[tuple[int, str]]:
        with self.connection() as db:
            rows = db.execute("SELECT id, title FROM goals ORDER BY end_date, title").fetchall()
            return [(int(row["id"]), str(row["title"])) for row in rows]

    def add_goal(
        self,
        *,
        title: str,
        description: str,
        period: str,
        category: str,
        start_date: str,
        end_date: str,
    ) -> int:
        with self.connection() as db:
            cursor = db.execute(
                """
                INSERT INTO goals(title, description, period, category, start_date, end_date)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (title.strip(), description.strip(), period, category, start_date, end_date),
            )
            return int(cursor.lastrowid)

    def update_goal(
        self,
        goal_id: int,
        *,
        title: str,
        description: str,
        period: str,
        category: str,
        start_date: str,
        end_date: str,
    ) -> None:
        with self.connection() as db:
            db.execute(
                """
                UPDATE goals SET title = ?, description = ?, period = ?, category = ?,
                    start_date = ?, end_date = ? WHERE id = ?
                """,
                (title.strip(), description.strip(), period, category, start_date, end_date, goal_id),
            )

    def delete_goal(self, goal_id: int) -> None:
        with self.connection() as db:
            db.execute("DELETE FROM goals WHERE id = ?", (goal_id,))

    def get_goal(self, goal_id: int) -> dict[str, Any] | None:
        with self.connection() as db:
            row = db.execute("SELECT * FROM goals WHERE id = ?", (goal_id,)).fetchone()
            return dict(row) if row else None

    def update_goal_description(
        self,
        goal_id: int,
        description: str,
    ) -> None:
        

        with self.connection() as db:
            db.execute(
                """
                UPDATE goals
                SET description = ?
                WHERE id = ?
                """,
                (
                    description.strip(),
                    goal_id,
                ),
            )
    
    # ---------- Finances ----------
    def list_transactions(self, month_prefix: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM transactions"
        params: list[Any] = []
        if month_prefix:
            query += " WHERE tx_date LIKE ?"
            params.append(f"{month_prefix}%")
        query += " ORDER BY tx_date DESC, id DESC"
        with self.connection() as db:
            return [dict(row) for row in db.execute(query, params).fetchall()]

    def add_transaction(
        self,
        *,
        kind: str,
        category: str,
        amount: float,
        description: str,
        tx_date: str,
    ) -> int:
        with self.connection() as db:
            cursor = db.execute(
                """
                INSERT INTO transactions(kind, category, amount, description, tx_date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (kind, category, float(amount), description.strip(), tx_date),
            )
            return int(cursor.lastrowid)

    def delete_transaction(self, transaction_id: int) -> None:
        with self.connection() as db:
            db.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))

    def finance_summary(self, month_prefix: str | None = None) -> dict[str, float]:
        query = """
            SELECT
              COALESCE(SUM(CASE WHEN kind = 'Ingreso' THEN amount ELSE 0 END), 0) AS income,
              COALESCE(SUM(CASE WHEN kind = 'Gasto' THEN amount ELSE 0 END), 0) AS expenses
            FROM transactions
        """
        params: list[Any] = []
        if month_prefix:
            query += " WHERE tx_date LIKE ?"
            params.append(f"{month_prefix}%")
        with self.connection() as db:
            row = db.execute(query, params).fetchone()
            income = float(row["income"])
            expenses = float(row["expenses"])
            return {"income": income, "expenses": expenses, "balance": income - expenses}

    # ---------- Profile ----------
    def total_xp(self) -> int:
        with self.connection() as db:
            row = db.execute("SELECT total_xp FROM profile WHERE id = 1").fetchone()
            return int(row["total_xp"]) if row else 0

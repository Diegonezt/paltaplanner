from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ...database import Database
from ..dialogs import GoalDialog


class GoalsPage(QWidget):
    data_changed = Signal()
    detail_requested = Signal(str, int)

    def __init__(self, db: Database, parent=None) -> None:
        super().__init__(parent)
        self.db = db

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(16)

        top = QHBoxLayout()
        labels = QVBoxLayout()
        title = QLabel("Metas")
        title.setObjectName("pageTitle")
        subtitle = QLabel("El avance se calcula automáticamente con las tareas asociadas.")
        subtitle.setObjectName("muted")
        labels.addWidget(title)
        labels.addWidget(subtitle)
        top.addLayout(labels)
        top.addStretch()
        add_button = QPushButton("+ Nueva meta")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.add_goal)
        top.addWidget(add_button)
        root.addLayout(top)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["Meta", "Periodo", "Área", "Desde", "Hasta", "Tareas", "Avance"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(
            lambda _index:
            self.open_selected_goal_detail()
        )
        root.addWidget(self.table, 1)

        actions = QHBoxLayout()
        edit = QPushButton("Editar")
        edit.clicked.connect(self.edit_goal)
        delete = QPushButton("Eliminar")
        delete.setObjectName("dangerButton")
        delete.clicked.connect(self.delete_goal)
        actions.addStretch()
        actions.addWidget(edit)
        actions.addWidget(delete)
        root.addLayout(actions)

    def _selected_goal_id(self) -> int | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return int(item.data(Qt.ItemDataRole.UserRole)) if item else None

    def open_selected_goal_detail(self) -> None:
        goal_id = self._selected_goal_id()

        if goal_id is None:
            return

        self.detail_requested.emit(
            "goal",
            goal_id,
        )

    def add_goal(self) -> None:
        dialog = GoalDialog(parent=self)
        if dialog.exec():
            self.db.add_goal(**dialog.values())
            self.refresh()
            self.data_changed.emit()

    def edit_goal(self) -> None:
        goal_id = self._selected_goal_id()
        if goal_id is None:
            QMessageBox.information(self, "Selecciona una meta", "Selecciona la meta que deseas editar.")
            return
        goal = self.db.get_goal(goal_id)
        if not goal:
            return
        dialog = GoalDialog(goal, self)
        if dialog.exec():
            self.db.update_goal(goal_id, **dialog.values())
            self.refresh()
            self.data_changed.emit()

    def delete_goal(self) -> None:
        goal_id = self._selected_goal_id()
        if goal_id is None:
            QMessageBox.information(self, "Selecciona una meta", "Selecciona la meta que deseas eliminar.")
            return
        answer = QMessageBox.question(
            self,
            "Eliminar meta",
            "¿Eliminar esta meta? Sus tareas se conservarán, pero quedarán sin meta asociada.",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.db.delete_goal(goal_id)
            self.refresh()
            self.data_changed.emit()

    def refresh(self) -> None:
        goals = self.db.list_goals()
        self.table.setRowCount(len(goals))
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        for row, goal in enumerate(goals):
            title = QTableWidgetItem(goal["title"])
            title.setData(Qt.ItemDataRole.UserRole, int(goal["id"]))
            values = [
                title,
                QTableWidgetItem(goal["period"]),
                QTableWidgetItem(goal["category"]),
                QTableWidgetItem(goal["start_date"]),
                QTableWidgetItem(goal["end_date"]),
                QTableWidgetItem(f"{goal['completed_count']}/{goal['task_count']}"),
            ]
            for column, item in enumerate(values):
                self.table.setItem(row, column, item)

            progress = QProgressBar()
            progress.setRange(0, 100)
            progress.setValue(int(goal["progress"]))
            progress.setFormat(f"{int(goal['progress'])}%")
            self.table.setCellWidget(row, 6, progress)

        for column in range(1, 6):
            self.table.resizeColumnToContents(column)

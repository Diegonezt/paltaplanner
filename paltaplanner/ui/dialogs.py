from __future__ import annotations

from datetime import date
from typing import Any

from PySide6.QtCore import QDate, QTime
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QSpinBox,
    QTextEdit,
    QTimeEdit,
    QVBoxLayout,
)

from .constants import FINANCE_CATEGORIES, GOAL_CATEGORIES, TASK_CATEGORIES


class TaskDialog(QDialog):
    def __init__(
        self,
        *,
        goals: list[tuple[int, str]],
        task: dict[str, Any] | None = None,
        initial_date: str | None = None,
        initial_category: str | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Editar tarea" if task else "Nueva tarea")
        self.setMinimumWidth(360)
        self.resize(520, 520)
        self.task = task or {}

        self.title_input = QLineEdit(self.task.get("title", ""))
        self.description_input = QTextEdit(self.task.get("description", ""))
        self.description_input.setFixedHeight(90)

        self.category_input = QComboBox()
        self.category_input.addItems(TASK_CATEGORIES)
        category = self.task.get("category") or initial_category or TASK_CATEGORIES[0]
        index = self.category_input.findText(category)
        self.category_input.setCurrentIndex(max(0, index))

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd-MM-yyyy")
        raw_date = self.task.get("due_date") or initial_date or date.today().isoformat()
        self.date_input.setDate(QDate.fromString(raw_date, "yyyy-MM-dd"))

        self.no_time_checkbox = QCheckBox("Sin hora específica")
        self.time_input = QTimeEdit()
        self.time_input.setDisplayFormat("HH:mm")
        raw_time = self.task.get("due_time", "")
        if raw_time:
            self.time_input.setTime(QTime.fromString(raw_time, "HH:mm"))
            self.no_time_checkbox.setChecked(False)
        else:
            self.time_input.setTime(QTime(9, 0))
            self.no_time_checkbox.setChecked(True)
        self.time_input.setEnabled(not self.no_time_checkbox.isChecked())
        self.no_time_checkbox.toggled.connect(lambda checked: self.time_input.setEnabled(not checked))

        self.points_input = QSpinBox()
        self.points_input.setRange(0, 500)
        self.points_input.setSingleStep(5)
        self.points_input.setValue(int(self.task.get("points", 10)))
        self.points_input.setSuffix(" XP")

        self.goal_input = QComboBox()
        self.goal_input.addItem("Sin meta asociada", None)
        for goal_id, title in goals:
            self.goal_input.addItem(title, goal_id)
        current_goal = self.task.get("goal_id")
        if current_goal is not None:
            for idx in range(self.goal_input.count()):
                if self.goal_input.itemData(idx) == current_goal:
                    self.goal_input.setCurrentIndex(idx)
                    break

        form = QFormLayout()
        form.setRowWrapPolicy(
            QFormLayout.RowWrapPolicy.WrapLongRows
        )
        form.addRow("Título", self.title_input)
        form.addRow("Descripción", self.description_input)
        form.addRow("Área", self.category_input)
        form.addRow("Fecha", self.date_input)
        form.addRow("Hora", self.time_input)
        form.addRow("", self.no_time_checkbox)
        form.addRow("Puntos", self.points_input)
        form.addRow("Meta", self.goal_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _validate(self) -> None:
        if not self.title_input.text().strip():
            QMessageBox.warning(self, "Falta información", "Escribe un título para la tarea.")
            return
        self.accept()

    def values(self) -> dict[str, Any]:
        return {
            "title": self.title_input.text().strip(),
            "description": self.description_input.toPlainText().strip(),
            "category": self.category_input.currentText(),
            "due_date": self.date_input.date().toString("yyyy-MM-dd"),
            "due_time": "" if self.no_time_checkbox.isChecked() else self.time_input.time().toString("HH:mm"),
            "points": self.points_input.value(),
            "goal_id": self.goal_input.currentData(),
        }


class GoalDialog(QDialog):
    def __init__(self, goal: dict[str, Any] | None = None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Editar meta" if goal else "Nueva meta")
        self.setMinimumWidth(360)
        self.resize(520, 520)
        self.goal = goal or {}

        self.title_input = QLineEdit(self.goal.get("title", ""))
        self.description_input = QTextEdit(self.goal.get("description", ""))
        self.description_input.setFixedHeight(90)

        self.period_input = QComboBox()
        self.period_input.addItems(["Semana", "Mes", "Año"])
        period_index = self.period_input.findText(self.goal.get("period", "Mes"))
        self.period_input.setCurrentIndex(max(0, period_index))

        self.category_input = QComboBox()
        self.category_input.addItems(GOAL_CATEGORIES)
        category_index = self.category_input.findText(self.goal.get("category", "General"))
        self.category_input.setCurrentIndex(max(0, category_index))

        today = QDate.currentDate()
        self.start_input = QDateEdit()
        self.start_input.setCalendarPopup(True)
        self.start_input.setDisplayFormat("dd-MM-yyyy")
        self.start_input.setDate(
            QDate.fromString(self.goal.get("start_date", ""), "yyyy-MM-dd")
            if self.goal.get("start_date")
            else today
        )

        self.end_input = QDateEdit()
        self.end_input.setCalendarPopup(True)
        self.end_input.setDisplayFormat("dd-MM-yyyy")
        self.end_input.setDate(
            QDate.fromString(self.goal.get("end_date", ""), "yyyy-MM-dd")
            if self.goal.get("end_date")
            else today.addMonths(1)
        )

        form = QFormLayout()
        form.setRowWrapPolicy(
                    QFormLayout.RowWrapPolicy.WrapLongRows
                )
        form.addRow("Meta", self.title_input)
        form.addRow("Descripción", self.description_input)
        form.addRow("Periodo", self.period_input)
        form.addRow("Área", self.category_input)
        form.addRow("Desde", self.start_input)
        form.addRow("Hasta", self.end_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _validate(self) -> None:
        if not self.title_input.text().strip():
            QMessageBox.warning(self, "Falta información", "Escribe un título para la meta.")
            return
        if self.end_input.date() < self.start_input.date():
            QMessageBox.warning(self, "Fechas inválidas", "La fecha final no puede ser anterior a la inicial.")
            return
        self.accept()

    def values(self) -> dict[str, Any]:
        return {
            "title": self.title_input.text().strip(),
            "description": self.description_input.toPlainText().strip(),
            "period": self.period_input.currentText(),
            "category": self.category_input.currentText(),
            "start_date": self.start_input.date().toString("yyyy-MM-dd"),
            "end_date": self.end_input.date().toString("yyyy-MM-dd"),
        }


class TransactionDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Nuevo movimiento")
        self.setMinimumWidth(360)
        self.resize(520, 520)

        self.kind_input = QComboBox()
        self.kind_input.addItems(["Ingreso", "Gasto"])

        self.category_input = QComboBox()
        self.category_input.setEditable(True)
        self.category_input.addItems(FINANCE_CATEGORIES)

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 999_999_999)
        self.amount_input.setDecimals(0)
        self.amount_input.setSingleStep(1000)
        self.amount_input.setPrefix("$ ")

        self.description_input = QLineEdit()

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd-MM-yyyy")
        self.date_input.setDate(QDate.currentDate())

        form = QFormLayout()
        form.setRowWrapPolicy(
                    QFormLayout.RowWrapPolicy.WrapLongRows
                )
        form.addRow("Tipo", self.kind_input)
        form.addRow("Categoría", self.category_input)
        form.addRow("Monto", self.amount_input)
        form.addRow("Descripción", self.description_input)
        form.addRow("Fecha", self.date_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _validate(self) -> None:
        if self.amount_input.value() <= 0:
            QMessageBox.warning(self, "Monto inválido", "El monto debe ser mayor que cero.")
            return
        if not self.category_input.currentText().strip():
            QMessageBox.warning(self, "Falta información", "Escribe una categoría.")
            return
        self.accept()

    def values(self) -> dict[str, Any]:
        return {
            "kind": self.kind_input.currentText(),
            "category": self.category_input.currentText().strip(),
            "amount": self.amount_input.value(),
            "description": self.description_input.text().strip(),
            "tx_date": self.date_input.date().toString("yyyy-MM-dd"),
        }

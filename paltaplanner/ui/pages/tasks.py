from __future__ import annotations

from PySide6.QtCore import QDate, QLocale, QTimer,Qt, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCalendarWidget,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
    QSplitter,
    QFrame,
    QGridLayout,
    QScrollArea,
)
from ..widgets import BentoCard
from ...database import Database
from ..constants import TASK_CATEGORIES
from ..dialogs import TaskDialog


class TaskTableController:
    db: Database
    table: QTableWidget
    data_changed: Signal

    def _configure_table(self, *, show_category: bool = True) -> None:
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels(
            [
                "Hecha",
                "Tarea",
                "Área",
                "Fecha",
                "Hora",
                "Meta",
                "XP",
            ]
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)

        self.table.setHorizontalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel
        )
        self.table.setVerticalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel
        )

        self.table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setMinimumSectionSize(46)

        for column in range(7):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.Interactive,
            )

        self.table.setColumnWidth(0, 62)
        self.table.setColumnWidth(1, 260)
        self.table.setColumnWidth(2, 120)
        self.table.setColumnWidth(3, 105)
        self.table.setColumnWidth(4, 75)
        self.table.setColumnWidth(5, 220)
        self.table.setColumnWidth(6, 65)

        self.table.setColumnHidden(2, not show_category)

        self.table.itemChanged.connect(
            self._completion_changed
        )
        self.table.doubleClicked.connect(
            lambda _index:
            self.open_selected_task_detail()
        )
    def _selected_task_id(self) -> int | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 1)
        return int(item.data(Qt.ItemDataRole.UserRole)) if item else None

    def open_selected_task_detail(self) -> None:
        task_id = self._selected_task_id()

        if task_id is None:
            return

        self.detail_requested.emit(
            "task",
            task_id,
        )

    def _fill_table(self, tasks: list[dict]) -> None:
        self.table.blockSignals(True)
        self.table.setRowCount(len(tasks))
        for row, task in enumerate(tasks):
            check_item = QTableWidgetItem()
            check_item.setFlags(
                Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsUserCheckable
            )
            check_item.setCheckState(
                Qt.CheckState.Checked if task["completed"] else Qt.CheckState.Unchecked
            )
            check_item.setData(Qt.ItemDataRole.UserRole, int(task["id"]))

            title_item = QTableWidgetItem(task["title"])
            title_item.setData(Qt.ItemDataRole.UserRole, int(task["id"]))
            if task["completed"]:
                font = title_item.font()
                font.setStrikeOut(True)
                title_item.setFont(font)

            items = [
                check_item,
                title_item,
                QTableWidgetItem(task["category"]),
                QTableWidgetItem(task["due_date"]),
                QTableWidgetItem(task["due_time"] or "—"),
                QTableWidgetItem(task.get("goal_title") or "—"),
                QTableWidgetItem(str(task["points"])),
            ]
            for column, item in enumerate(items):
                item.setToolTip(item.text())
                self.table.setItem(row, column, item)
        self.table.blockSignals(False)

    def _completion_changed(self, item: QTableWidgetItem) -> None:
        if item.column() != 0:
            return
        task_id = item.data(Qt.ItemDataRole.UserRole)
        if task_id is None:
            return
        completed = item.checkState() == Qt.CheckState.Checked
        delta = self.db.set_task_completed(int(task_id), completed)
        if delta > 0:
            QMessageBox.information(self.table, "¡Tarea completada!", f"Ganaste {delta} XP.")
        self.refresh()
        self.data_changed.emit()

    def edit_selected_task(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            QMessageBox.information(self.table, "Selecciona una tarea", "Selecciona la tarea que deseas editar.")
            return
        task = self.db.get_task(task_id)
        if not task:
            return
        dialog = TaskDialog(goals=self.db.goal_choices(), task=task, parent=self.table)
        if dialog.exec():
            self.db.update_task(task_id, **dialog.values())
            self.refresh()
            self.data_changed.emit()

    def delete_selected_task(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            QMessageBox.information(self.table, "Selecciona una tarea", "Selecciona la tarea que deseas eliminar.")
            return
        answer = QMessageBox.question(
            self.table,
            "Eliminar tarea",
            "¿Eliminar esta tarea? Si ya estaba completada, también se descontará su XP.",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.db.delete_task(task_id)
            self.refresh()
            self.data_changed.emit()


class PlannerPage(QWidget, TaskTableController):
    data_changed = Signal()
    detail_requested = Signal(str, int)

    def __init__(
    self,
    db: Database,
    parent=None,
) -> None:
        super().__init__(parent)

        self.db = db
        self._bento_mode: str | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(16)

        # ==========================================
        # Encabezado
        # ==========================================

        top = QHBoxLayout()

        labels = QVBoxLayout()

        title = QLabel("Planificador")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Organiza cada día y revisa tu calendario."
        )
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)

        labels.addWidget(title)
        labels.addWidget(subtitle)

        top.addLayout(labels)
        top.addStretch()

        root.addLayout(top)

        # ==========================================
        # Filtros
        # ==========================================

        self.view_filter = QComboBox()
        self.view_filter.addItems(
            ["Día", "Semana", "Mes"]
        )

        self.category_filter = QComboBox()
        self.category_filter.addItems(
            ["Todas", *TASK_CATEGORIES]
        )

        # ==========================================
        # Calendario
        # ==========================================

        self.calendar = QCalendarWidget()
        self.calendar.setLocale(QLocale("es_CL"))
        self.calendar.setGridVisible(True)
        self.calendar.setMinimumSize(260, 225)

        self.calendar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        # ==========================================
        # Fecha seleccionada
        # ==========================================

        self.selected_date_label = QLabel()
        self.selected_date_label.setObjectName(
            "sectionTitle"
        )
        self.selected_date_label.setWordWrap(True)

        # ==========================================
        # Tabla
        # ==========================================

        self.table = QTableWidget()
        self.table.setMinimumWidth(0)

        self._configure_table(
            show_category=True
        )

        # ==========================================
        # Botones
        # ==========================================

        self.add_button = QPushButton(
            "+ Nueva tarea"
        )
        self.add_button.setObjectName(
            "primaryButton"
        )

        self.edit_button = QPushButton(
            "Editar"
        )

        self.delete_button = QPushButton(
            "Eliminar"
        )
        self.delete_button.setObjectName(
            "dangerButton"
        )

        # ==========================================
        # Conexiones
        # ==========================================

        self.view_filter.currentTextChanged.connect(
            lambda _value: self.refresh()
        )

        self.category_filter.currentTextChanged.connect(
            lambda _value: self.refresh()
        )

        self.calendar.selectionChanged.connect(
            self.refresh
        )

        self.add_button.clicked.connect(
            self.add_task
        )

        self.edit_button.clicked.connect(
            self.edit_selected_task
        )

        self.delete_button.clicked.connect(
            self.delete_selected_task
        )

        # ==========================================
        # Diseño Bento
        # ==========================================

        self._build_bento_ui(root)

        # Mostrar las tareas al iniciar.
        self.refresh()
    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)

        if hasattr(self, "bento_grid"):
            self._apply_bento_layout(
                event.size().width()
            )

    def add_task(self) -> None:
        selected = self.calendar.selectedDate().toString("yyyy-MM-dd")
        initial_category = self.category_filter.currentText()
        if initial_category == "Todas":
            initial_category = None
        dialog = TaskDialog(
            goals=self.db.goal_choices(),
            initial_date=selected,
            initial_category=initial_category,
            parent=self,
        )
        if dialog.exec():
            self.db.add_task(**dialog.values())
            self.refresh()
            self.data_changed.emit()

    def refresh(self) -> None:
        selected = self.calendar.selectedDate()
        view = self.view_filter.currentText()

        locale_es = QLocale("es_CL")

        if view == "Semana":
            start = selected.addDays(-(selected.dayOfWeek() - 1))
            end = start.addDays(6)

            self.selected_date_label.setText(
                f"Semana del {start.toString('dd-MM-yyyy')} "
                f"al {end.toString('dd-MM-yyyy')}"
            )

        elif view == "Mes":
            start = selected.addDays(-(selected.day() - 1))
            end = start.addMonths(1).addDays(-1)

            month_text = locale_es.toString(
                selected,
                "MMMM 'de' yyyy",
            )

            self.selected_date_label.setText(
                month_text[:1].upper() + month_text[1:]
            )

        else:
            start = selected
            end = selected

            date_text = locale_es.toString(
                selected,
                "dddd d 'de' MMMM 'de' yyyy",
            )

            self.selected_date_label.setText(
                date_text[:1].upper() + date_text[1:]
            )

        tasks = self.db.list_tasks_range(
            start_date=start.toString("yyyy-MM-dd"),
            end_date=end.toString("yyyy-MM-dd"),
            category=self.category_filter.currentText(),
        )

        self._fill_table(tasks)
    def _build_bento_ui(
        self,
        root: QVBoxLayout,
    ) -> None:

        self._bento_mode: str | None = None

        self.bento_scroll = QScrollArea()
        self.bento_scroll.setObjectName(
            "bentoScroll"
        )

        self.bento_scroll.setWidgetResizable(
            True
        )

        self.bento_scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.bento_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.bento_container = QWidget()
        self.bento_container.setObjectName(
            "pageContent"
        )

        self.bento_grid = QGridLayout(
            self.bento_container
        )

        self.bento_grid.setContentsMargins(
            6,
            6,
            6,
            6,
        )

        self.bento_grid.setHorizontalSpacing(12)
        self.bento_grid.setVerticalSpacing(12)

        # -------------------------
        # Tarjeta calendario
        # -------------------------

        self.calendar_card = BentoCard(
            title="Calendario",
            subtitle="Selecciona el día que quieres organizar.",
            accent="#E8B949",
            star_count=12,
        )

        self.calendar_card.setMinimumSize(
            280,
            360,
        )

        self.calendar.setMinimumHeight(280)
        self.calendar.setMinimumWidth(0)

        self.calendar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.calendar_card.add_widget(
            self.calendar,
            1,
        )

        # -------------------------
        # Tarjeta filtros
        # -------------------------

        self.filters_card = BentoCard(
            title="Vista",
            subtitle="Cambia entre día, semana y mes.",
            accent="#4F8B57",
            star_count=8,
        )

        filters_grid = QGridLayout()
        filters_grid.setContentsMargins(0, 0, 0, 0)
        filters_grid.setHorizontalSpacing(10)
        filters_grid.setVerticalSpacing(10)

        view_label = QLabel("Periodo")
        view_label.setObjectName("muted")

        category_label = QLabel("Área")
        category_label.setObjectName("muted")

        filters_grid.addWidget(
            view_label,
            0,
            0,
        )
        filters_grid.addWidget(
            self.view_filter,
            0,
            1,
        )

        filters_grid.addWidget(
            category_label,
            1,
            0,
        )
        filters_grid.addWidget(
            self.category_filter,
            1,
            1,
        )

        filters_grid.setColumnStretch(1, 1)

        self.filters_card.add_layout(
            filters_grid
        )

        self.selected_date_label.setWordWrap(True)
        self.selected_date_label.setObjectName(
            "sectionTitle"
        )

        self.filters_card.add_widget(
            self.selected_date_label
        )

        # -------------------------
        # Tarjeta acciones
        # -------------------------

        self.actions_card = BentoCard(
            title="Acciones rápidas",
            subtitle="Gestiona las tareas seleccionadas.",
            accent="#79583F",
            star_count=7,
        )

        actions_layout = QVBoxLayout()
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(8)

        self.add_button.setObjectName(
            "primaryButton"
        )

        self.delete_button.setObjectName(
            "dangerButton"
        )

        actions_layout.addWidget(
            self.add_button
        )
        actions_layout.addWidget(
            self.edit_button
        )
        actions_layout.addWidget(
            self.delete_button
        )

        actions_layout.addStretch()

        self.actions_card.add_layout(
            actions_layout
        )

        # -------------------------
        # Tarjeta tareas
        # -------------------------

        self.tasks_card = BentoCard(
            title="Tareas planificadas",
            subtitle=(
                "Marca tareas como completadas o edita "
                "su fecha, meta y experiencia."
            ),
            accent="#E8B949",
            star_count=14,
        )

        self.tasks_card.setMinimumHeight(380)

        self.table.setMinimumWidth(0)
        self.table.setMinimumHeight(300)

        self.table.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.tasks_card.add_widget(
            self.table,
            1,
        )

        self.bento_scroll.setWidget(
            self.bento_container
        )

        root.addWidget(
            self.bento_scroll,
            1,
        )

        QTimer.singleShot(
            0,
            lambda: self._apply_bento_layout(
                self.width()
            ),
        )
    def _clear_bento_grid(self) -> None:
    
        while self.bento_grid.count():
            self.bento_grid.takeAt(0)

        for column in range(4):
            self.bento_grid.setColumnStretch(
                column,
                0,
            )

        for row in range(8):
            self.bento_grid.setRowStretch(
                row,
                0,
            )

    def _apply_bento_layout(
        self,
        width: int,
    ) -> None:

        if width >= 1180:
            mode = "large"
        elif width >= 820:
            mode = "medium"
        else:
            mode = "small"

        if mode == self._bento_mode:
            return

        self._bento_mode = mode
        self._clear_bento_grid()

        if mode == "large":
            # Calendario alto a la izquierda.
            self.bento_grid.addWidget(
                self.calendar_card,
                0,
                0,
                3,
                1,
            )

            # Dos tarjetas pequeñas arriba.
            self.bento_grid.addWidget(
                self.filters_card,
                0,
                1,
                1,
                1,
            )

            self.bento_grid.addWidget(
                self.actions_card,
                0,
                2,
                1,
                1,
            )

            # Tabla grande ocupando 2x2.
            self.bento_grid.addWidget(
                self.tasks_card,
                1,
                1,
                2,
                2,
            )

            self.bento_grid.setColumnStretch(
                0,
                1,
            )
            self.bento_grid.setColumnStretch(
                1,
                1,
            )
            self.bento_grid.setColumnStretch(
                2,
                1,
            )

            self.bento_grid.setRowStretch(
                1,
                1,
            )
            self.bento_grid.setRowStretch(
                2,
                1,
            )

        elif mode == "medium":
            # Calendario ocupa dos filas.
            self.bento_grid.addWidget(
                self.calendar_card,
                0,
                0,
                2,
                1,
            )

            self.bento_grid.addWidget(
                self.filters_card,
                0,
                1,
                1,
                1,
            )

            self.bento_grid.addWidget(
                self.actions_card,
                1,
                1,
                1,
                1,
            )

            # Tabla debajo, usando todo el ancho.
            self.bento_grid.addWidget(
                self.tasks_card,
                2,
                0,
                1,
                2,
            )

            self.bento_grid.setColumnStretch(
                0,
                1,
            )
            self.bento_grid.setColumnStretch(
                1,
                1,
            )

            self.bento_grid.setRowStretch(
                2,
                1,
            )

        else:
            # En ventanas pequeñas todo queda vertical.
            self.bento_grid.addWidget(
                self.filters_card,
                0,
                0,
            )

            self.bento_grid.addWidget(
                self.calendar_card,
                1,
                0,
            )

            self.bento_grid.addWidget(
                self.actions_card,
                2,
                0,
            )

            self.bento_grid.addWidget(
                self.tasks_card,
                3,
                0,
            )

            self.bento_grid.setColumnStretch(
                0,
                1,
            )

            self.bento_grid.setRowStretch(
                3,
                1,
            )

        self.bento_container.adjustSize()


class TaskAreaPage(QWidget, TaskTableController):
    data_changed = Signal()
    detail_requested = Signal(str, int)

    def __init__(self, db: Database, category: str, description: str, parent=None) -> None:
        super().__init__(parent)
        self.db = db
        self.category = category

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(16)

        top = QHBoxLayout()
        labels = QVBoxLayout()
        title = QLabel(category)
        title.setObjectName("pageTitle")
        subtitle = QLabel(description)
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)
        labels.addWidget(title)
        labels.addWidget(subtitle)
        top.addLayout(labels)
        top.addStretch()
        new_button = QPushButton("+ Nueva tarea")
        new_button.setObjectName("primaryButton")
        new_button.clicked.connect(self.add_task)
        top.addWidget(new_button)
        root.addLayout(top)

        self.table = QTableWidget()
        self.table.setMinimumWidth(0)
        self._configure_table(show_category=False)
        root.addWidget(self.table, 1)

        actions = QHBoxLayout()
        edit = QPushButton("Editar")
        edit.clicked.connect(self.edit_selected_task)
        delete = QPushButton("Eliminar")
        delete.setObjectName("dangerButton")
        delete.clicked.connect(self.delete_selected_task)
        actions.addStretch()
        actions.addWidget(edit)
        actions.addWidget(delete)
        root.addLayout(actions)

    def add_task(self) -> None:
        dialog = TaskDialog(
            goals=self.db.goal_choices(),
            initial_date=QDate.currentDate().toString("yyyy-MM-dd"),
            initial_category=self.category,
            parent=self,
        )
        if dialog.exec():
            values = dialog.values()
            values["category"] = self.category
            self.db.add_task(**values)
            self.refresh()
            self.data_changed.emit()

    def refresh(self) -> None:
        tasks = self.db.list_tasks(category=self.category, include_all_dates=True)
        self._fill_table(tasks)

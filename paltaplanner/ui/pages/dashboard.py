from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, QLocale, Qt, QTimer
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ...database import Database
from ...services.formatting import money
from ...services.gamification import calculate_level
from ..widgets import LevelCard, MetricCard


class DashboardPage(QWidget):
    """Página principal de resumen."""

    def __init__(
        self,
        db: Database,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self.db = db

        self._metric_columns = 0
        self._details_mode: str | None = None

        # ==========================================
        # Scroll principal
        # ==========================================

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        outer.addWidget(self.scroll)

        self.content_widget = QWidget()
        self.content_widget.setObjectName(
            "pageContent"
        )

        self.scroll.setWidget(
            self.content_widget
        )

        self.root = QVBoxLayout(
            self.content_widget
        )

        self.root.setContentsMargins(
            28,
            24,
            28,
            28,
        )

        self.root.setSpacing(18)

        # ==========================================
        # Encabezado
        # ==========================================

        title = QLabel("Resumen")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Tu día, tus metas, tus finanzas "
            "y tu progreso en un solo lugar."
        )

        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)

        self.root.addWidget(title)
        self.root.addWidget(subtitle)

        # ==========================================
        # Tarjetas de métricas
        # ==========================================

        self.metrics_grid = QGridLayout()
        self.metrics_grid.setHorizontalSpacing(14)
        self.metrics_grid.setVerticalSpacing(14)

        self.today_card = MetricCard(
            "Tareas de hoy"
        )

        self.completed_card = MetricCard(
            "Completadas hoy"
        )

        self.goals_card = MetricCard(
            "Metas activas"
        )

        self.balance_card = MetricCard(
            "Balance del mes"
        )

        self.metric_cards = [
            self.today_card,
            self.completed_card,
            self.goals_card,
            self.balance_card,
        ]

        self.root.addLayout(
            self.metrics_grid
        )

        # ==========================================
        # Nivel
        # ==========================================

        self.level_card = LevelCard()

        self.root.addWidget(
            self.level_card
        )

        # ==========================================
        # Paneles de tareas y metas
        # ==========================================

        (
            self.tasks_panel,
            self.tasks_content,
        ) = self._create_panel(
            "Próximas tareas",
            "Tus tareas pendientes más cercanas.",
        )

        (
            self.goals_panel,
            self.goals_content,
        ) = self._create_panel(
            "Progreso de metas",
            "Avance calculado según las tareas asociadas.",
        )

        self.details_grid = QGridLayout()
        self.details_grid.setHorizontalSpacing(14)
        self.details_grid.setVerticalSpacing(14)

        self.root.addLayout(
            self.details_grid
        )

        self.root.addStretch()

        # Aplicar distribución inicial.
        self._reflow_metrics(4)

        QTimer.singleShot(
            0,
            lambda: self._update_responsive_layout(
                self.width()
            ),
        )

        self.refresh()

    # ==============================================
    # Creación de paneles
    # ==============================================

    def _create_panel(
        self,
        title: str,
        subtitle: str,
    ) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("card")

        frame.setMinimumWidth(0)
        frame.setMinimumHeight(320)

        frame.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.MinimumExpanding,
        )

        frame_layout = QVBoxLayout(frame)

        frame_layout.setContentsMargins(
            18,
            16,
            18,
            16,
        )

        frame_layout.setSpacing(10)

        heading = QLabel(title)
        heading.setObjectName("sectionTitle")
        heading.setWordWrap(True)

        description = QLabel(subtitle)
        description.setObjectName("muted")
        description.setWordWrap(True)

        frame_layout.addWidget(heading)
        frame_layout.addWidget(description)

        content_widget = QWidget()
        content_widget.setObjectName(
            "dashboardPanelContent"
        )

        content_widget.setMinimumWidth(0)

        content_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.MinimumExpanding,
        )

        content_layout = QVBoxLayout(
            content_widget
        )

        content_layout.setContentsMargins(
            0,
            4,
            0,
            0,
        )

        content_layout.setSpacing(9)

        frame_layout.addWidget(
            content_widget,
            1,
        )

        return frame, content_layout

    # ==============================================
    # Responsive
    # ==============================================

    def _reflow_metrics(
        self,
        columns: int,
    ) -> None:
        if columns == self._metric_columns:
            return

        self._metric_columns = columns

        while self.metrics_grid.count():
            self.metrics_grid.takeAt(0)

        for column in range(4):
            self.metrics_grid.setColumnStretch(
                column,
                0,
            )

        for index, card in enumerate(
            self.metric_cards
        ):
            row = index // columns
            column = index % columns

            self.metrics_grid.addWidget(
                card,
                row,
                column,
            )

        for column in range(columns):
            self.metrics_grid.setColumnStretch(
                column,
                1,
            )

    def _reflow_details(
        self,
        mode: str,
    ) -> None:
        if mode == self._details_mode:
            return

        self._details_mode = mode

        while self.details_grid.count():
            self.details_grid.takeAt(0)

        self.details_grid.setColumnStretch(
            0,
            0,
        )

        self.details_grid.setColumnStretch(
            1,
            0,
        )

        if mode == "horizontal":
            self.details_grid.addWidget(
                self.tasks_panel,
                0,
                0,
            )

            self.details_grid.addWidget(
                self.goals_panel,
                0,
                1,
            )

            self.details_grid.setColumnStretch(
                0,
                3,
            )

            self.details_grid.setColumnStretch(
                1,
                2,
            )

        else:
            self.details_grid.addWidget(
                self.tasks_panel,
                0,
                0,
            )

            self.details_grid.addWidget(
                self.goals_panel,
                1,
                0,
            )

            self.details_grid.setColumnStretch(
                0,
                1,
            )

    def _update_responsive_layout(
        self,
        width: int,
    ) -> None:
        if width >= 1050:
            metric_columns = 4
        elif width >= 600:
            metric_columns = 2
        else:
            metric_columns = 1

        self._reflow_metrics(
            metric_columns
        )

        if width >= 850:
            self._reflow_details(
                "horizontal"
            )
        else:
            self._reflow_details(
                "vertical"
            )

    def resizeEvent(
        self,
        event: QResizeEvent,
    ) -> None:
        super().resizeEvent(event)

        self._update_responsive_layout(
            event.size().width()
        )

    # ==============================================
    # Limpieza de listas
    # ==============================================

    @staticmethod
    def _clear_layout(
        layout: QVBoxLayout,
    ) -> None:
        while layout.count():
            item = layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    # ==============================================
    # Tareas
    # ==============================================

    def _create_task_row(
        self,
        task: dict,
    ) -> QFrame:
        row = QFrame()
        row.setObjectName("taskRow")

        row.setMinimumHeight(72)
        row.setMinimumWidth(0)

        row.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )

        row_layout = QHBoxLayout(row)

        row_layout.setContentsMargins(
            13,
            10,
            13,
            10,
        )

        row_layout.setSpacing(12)

        texts = QVBoxLayout()
        texts.setSpacing(4)

        title = QLabel(
            task["title"]
        )

        title.setObjectName(
            "dashboardTaskTitle"
        )

        title.setWordWrap(True)

        date_text = task.get(
            "due_date",
            "",
        )

        qdate = QDate.fromString(
            date_text,
            "yyyy-MM-dd",
        )

        if qdate.isValid():
            date_text = QLocale(
                "es_CL"
            ).toString(
                qdate,
                "ddd d 'de' MMM",
            )

            date_text = (
                date_text[:1].upper()
                + date_text[1:]
            )

        time_text = (
            f" · {task['due_time']}"
            if task.get("due_time")
            else ""
        )

        metadata = QLabel(
            f"{task.get('category', 'Sin área')}"
            f" · {date_text}"
            f"{time_text}"
        )

        metadata.setObjectName("muted")
        metadata.setWordWrap(True)

        texts.addWidget(title)
        texts.addWidget(metadata)

        xp_label = QLabel(
            f"+{int(task.get('points', 0))} XP"
        )

        xp_label.setObjectName(
            "xpBadge"
        )

        xp_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        xp_label.setMinimumWidth(65)

        row_layout.addLayout(
            texts,
            1,
        )

        row_layout.addWidget(
            xp_label,
            0,
            Qt.AlignmentFlag.AlignVCenter,
        )

        return row

    # ==============================================
    # Metas
    # ==============================================

    def _create_goal_row(
        self,
        goal: dict,
    ) -> QFrame:
        row = QFrame()
        row.setObjectName(
            "goalProgressRow"
        )

        row.setMinimumHeight(112)
        row.setMinimumWidth(0)

        row.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )

        layout = QGridLayout(row)

        layout.setContentsMargins(
            13,
            11,
            13,
            11,
        )

        layout.setHorizontalSpacing(12)
        layout.setVerticalSpacing(7)

        title = QLabel(
            goal["title"]
        )

        title.setObjectName(
            "dashboardGoalTitle"
        )

        title.setWordWrap(True)

        progress = max(
            0,
            min(
                100,
                int(goal.get("progress", 0)),
            ),
        )

        percentage = QLabel(
            f"{progress}%"
        )

        percentage.setObjectName(
            "goalPercentage"
        )

        percentage.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        information = QLabel(
            f"{goal.get('period', '—')}"
            f" · {goal.get('category', 'Todas')}"
        )

        information.setObjectName("muted")
        information.setWordWrap(True)

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(progress)
        bar.setTextVisible(True)

        completed = int(
            goal.get(
                "completed_count",
                0,
            )
        )

        total = int(
            goal.get(
                "task_count",
                0,
            )
        )

        bar.setFormat(
            f"{completed}/{total} tareas"
        )

        layout.addWidget(
            title,
            0,
            0,
        )

        layout.addWidget(
            percentage,
            0,
            1,
        )

        layout.addWidget(
            information,
            1,
            0,
            1,
            2,
        )

        layout.addWidget(
            bar,
            2,
            0,
            1,
            2,
        )

        layout.setColumnStretch(
            0,
            1,
        )

        return row

    # ==============================================
    # Actualización de datos
    # ==============================================

    def refresh(self) -> None:
        # --------------------------
        # Resumen diario
        # --------------------------

        today = self.db.today_summary()

        total = int(
            today.get("total", 0)
        )

        completed = int(
            today.get("completed", 0)
        )

        pending_xp = int(
            today.get("pending_xp", 0)
        )

        percent = (
            int((completed / total) * 100)
            if total
            else 0
        )

        self.today_card.set_value(
            str(total),
            f"{pending_xp} XP todavía disponibles",
        )

        self.completed_card.set_value(
            f"{completed}/{total}",
            f"{percent}% del día completado",
        )

        # --------------------------
        # Metas
        # --------------------------

        goals = self.db.list_goals()

        self.goals_card.set_value(
            str(len(goals)),
            "Semana, mes y año",
        )

        # --------------------------
        # Finanzas
        # --------------------------

        month = date.today().strftime(
            "%Y-%m"
        )

        finance = self.db.finance_summary(
            month
        )

        self.balance_card.set_value(
            money(finance["balance"]),
            "Balance del mes actual",
        )

        # --------------------------
        # Nivel
        # --------------------------

        level = calculate_level(
            self.db.total_xp()
        )

        self.level_card.set_state(
            level=level.level,
            total_xp=level.total_xp,
            current=level.xp_in_level,
            needed=level.xp_needed,
            percent=level.progress_percent,
        )

        # --------------------------
        # Próximas tareas
        # --------------------------

        self._clear_layout(
            self.tasks_content
        )

        upcoming = self.db.upcoming_tasks(
            8
        )

        if not upcoming:
            empty = QLabel(
                "No tienes tareas pendientes próximas."
            )

            empty.setObjectName("muted")
            empty.setWordWrap(True)

            empty.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            empty.setMinimumHeight(100)

            self.tasks_content.addWidget(
                empty
            )

        else:
            for task in upcoming:
                self.tasks_content.addWidget(
                    self._create_task_row(task)
                )

        self.tasks_content.addStretch(1)

        # --------------------------
        # Progreso de metas
        # --------------------------

        self._clear_layout(
            self.goals_content
        )

        if not goals:
            empty = QLabel(
                "Crea una meta y asígnale tareas "
                "para calcular su avance."
            )

            empty.setObjectName("muted")
            empty.setWordWrap(True)

            empty.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            empty.setMinimumHeight(100)

            self.goals_content.addWidget(
                empty
            )

        else:
            for goal in goals[:6]:
                self.goals_content.addWidget(
                    self._create_goal_row(goal)
                )

        self.goals_content.addStretch(1)

        self.content_widget.adjustSize()
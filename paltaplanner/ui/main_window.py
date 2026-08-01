from __future__ import annotations

from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QIcon, QPixmap, QResizeEvent
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QApplication,
    QMessageBox,
    QTabWidget,
)

from .pages.detail import DetailPage
from ..config import APP_NAME, APP_VERSION, logo_path
from ..database import Database
from .pages.dashboard import DashboardPage
from .pages.finance import FinancePage
from .pages.goals import GoalsPage
from .pages.tasks import PlannerPage, TaskAreaPage
from .styles import get_stylesheet


class MainWindow(QMainWindow):
    EXPANDED_SIDEBAR_WIDTH = 235
    COMPACT_SIDEBAR_WIDTH = 76
    AUTO_COLLAPSE_WIDTH = 980
    def __init__(self, db: Database) -> None:
        super().__init__()
        self.db = db
        self.settings = QSettings(
            "PaltaByte",
            "PaltaPlanner",
        )

        self.current_theme = self.settings.value(
            "appearance/theme",
            "dark",
            type=str,
        )

        if self.current_theme not in {"dark", "light"}:
            self.current_theme = "dark"
        self._sidebar_collapsed = False
        self._manual_sidebar_state: bool | None = None
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(760, 520)
        self.resize(1360, 840)

        icon_file = logo_path()
        if icon_file.exists():
            self.setWindowIcon(QIcon(str(icon_file)))

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = self._build_sidebar()
        root.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.stack.setMinimumWidth(0)

        self.workspace = QTabWidget()

        self.workspace.setObjectName(
            "workspaceTabs"
        )

        self.workspace.setTabsClosable(
            True
        )

        self.workspace.setMovable(
            True
        )

        self.workspace.setDocumentMode(
            True
        )

        self.workspace.tabCloseRequested.connect(
            self.close_workspace_tab
        )

        # La primera pestaña contiene toda la aplicación normal.
        self.workspace.addTab(
            self.stack,
            "Inicio",
        )

        # La pestaña Inicio no se cierra.
        self.workspace.tabBar().setTabButton(
            0,
            self.workspace.tabBar().ButtonPosition.RightSide,
            None,
        )

        root.addWidget(
            self.workspace,
            1,
        )

        self.pages = [
            DashboardPage(db),
            PlannerPage(db),
            TaskAreaPage(db, "Estudios", "Planifica clases, evaluaciones, lecturas y sesiones de estudio."),
            TaskAreaPage(db, "Contenido", "Organiza ideas, guiones, grabaciones, edición y publicaciones."),
            TaskAreaPage(db, "Trabajo", "Controla turnos, pendientes laborales."),
            TaskAreaPage(db, "Proyecto personal", "Otros proyectos."),
            GoalsPage(db),
            FinancePage(db),
        ]
        for page in self.pages:
            self.stack.addWidget(page)

            if hasattr(page, "data_changed"):
                page.data_changed.connect(
                    self.refresh_all
                )

            if hasattr(page, "detail_requested"):
                page.detail_requested.connect(
                    self.open_detail_tab
                )

        for index, button in enumerate(self.nav_buttons):
            button.clicked.connect(lambda checked=False, i=index: self.show_page(i))

        self.nav_buttons[0].setChecked(True)
        self.show_page(0)
        self._apply_sidebar_state(
        self.width() < self.AUTO_COLLAPSE_WIDTH
        )

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(self.EXPANDED_SIDEBAR_WIDTH)

        self.sidebar_layout = QVBoxLayout(sidebar)
        self.sidebar_layout.setContentsMargins(18, 20, 18, 18)
        self.sidebar_layout.setSpacing(7)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(8)

        self.logo_label = QLabel()
        self.logo_label.setFixedSize(46, 46)

        pixmap = QPixmap(str(logo_path()))
        if not pixmap.isNull():
            self.logo_label.setPixmap(
                pixmap.scaled(
                    44,
                    44,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

        self.brand_name = QLabel(APP_NAME)
        self.brand_name.setObjectName("brandName")

        self.sidebar_toggle = QPushButton("‹")
        self.sidebar_toggle.setObjectName("sidebarToggle")
        self.sidebar_toggle.setToolTip("Contraer o ampliar menú")
        self.sidebar_toggle.setFixedSize(36, 36)
        self.sidebar_toggle.clicked.connect(self._toggle_sidebar)

        brand_row.addWidget(self.logo_label)
        brand_row.addWidget(self.brand_name)
        brand_row.addStretch()
        brand_row.addWidget(self.sidebar_toggle)

        self.sidebar_layout.addLayout(brand_row)
        self.sidebar_layout.addSpacing(12)

        self.nav_labels = [
            ("⌂  Resumen", "⌂"),
            ("▣  Planificador", "▣"),
            ("◉  Estudios", "◉"),
            ("▶  Contenido", "▶"),
            ("◆  Trabajo", "◆"),
            ("✦  Proyectos", "✦"),
            ("◎  Metas", "◎"),
            ("$  Finanzas", "$"),
        ]

        self.nav_buttons: list[QPushButton] = []

        group = QButtonGroup(sidebar)
        group.setExclusive(True)

        for full_label, compact_label in self.nav_labels:
            button = QPushButton(full_label)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )

            group.addButton(button)
            self.nav_buttons.append(button)
            self.sidebar_layout.addWidget(button)

        self.sidebar_layout.addStretch()
        self.theme_button = QPushButton()
        self.theme_button.setObjectName("themeButton")

        self.theme_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.theme_button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        self.theme_button.clicked.connect(
            self._toggle_theme
        )

        self._update_theme_button()

        self.sidebar_layout.addWidget(
            self.theme_button
        )

        self.sidebar_hint = QLabel(
            "Tus datos se guardan localmente en este equipo."
        )
        self.sidebar_hint.setWordWrap(True)
        self.sidebar_hint.setObjectName("muted")

        self.version_label = QLabel(f"Versión {APP_VERSION}")
        self.version_label.setObjectName("muted")

        self.sidebar_layout.addWidget(self.sidebar_hint)
        self.sidebar_layout.addWidget(self.version_label)

        return sidebar

    def _toggle_sidebar(self) -> None:
        nuevo_estado = not self._sidebar_collapsed
        self._manual_sidebar_state = nuevo_estado
        self._apply_sidebar_state(nuevo_estado)

    def _apply_sidebar_state(self, collapsed: bool) -> None:
        self._sidebar_collapsed = collapsed

        if collapsed:
            self.sidebar.setFixedWidth(self.COMPACT_SIDEBAR_WIDTH)
            self.sidebar_layout.setContentsMargins(10, 16, 10, 16)
        else:
            self.sidebar.setFixedWidth(self.EXPANDED_SIDEBAR_WIDTH)
            self.sidebar_layout.setContentsMargins(18, 20, 18, 18)

        self.logo_label.setVisible(not collapsed)
        self.brand_name.setVisible(not collapsed)
        self.sidebar_hint.setVisible(not collapsed)
        self.version_label.setVisible(not collapsed)

        self.sidebar_toggle.setText("☰" if collapsed else "‹")

        for button, labels in zip(self.nav_buttons, self.nav_labels):
            full_label, compact_label = labels

            if collapsed:
                button.setText(compact_label)
                button.setToolTip(full_label.replace("  ", " "))
            else:
                button.setText(full_label)
                button.setToolTip("")

            button.setProperty("compact", collapsed)

            # Hace que Qt vuelva a aplicar el CSS.
            button.style().unpolish(button)
            button.style().polish(button)
        self._update_theme_button()
    def _toggle_theme(self) -> None:
        """Alterna entre tema claro y oscuro."""

        if self.current_theme == "dark":
            self.current_theme = "light"
        else:
            self.current_theme = "dark"

        app = QApplication.instance()

        if app is not None:
            app.setStyleSheet(
                get_stylesheet(self.current_theme)
            )

        self.settings.setValue(
            "appearance/theme",
            self.current_theme,
        )

        self.settings.sync()

        self._update_theme_button()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)

        if not hasattr(self, "sidebar"):
            return

        ventana_pequena = event.size().width() < self.AUTO_COLLAPSE_WIDTH

        if ventana_pequena:
            self._apply_sidebar_state(True)
        elif self._manual_sidebar_state is None:
            self._apply_sidebar_state(False)
        else:
            self._apply_sidebar_state(self._manual_sidebar_state)
    def _update_theme_button(self) -> None:
        """Actualiza el texto del botón según el tema actual."""

        if not hasattr(self, "theme_button"):
            return

        if self.current_theme == "dark":
            full_text = "☀  Modo claro"
            compact_text = "☀"
            tooltip = "Cambiar al modo claro"
        else:
            full_text = "☾  Modo oscuro"
            compact_text = "☾"
            tooltip = "Cambiar al modo oscuro"

        if self._sidebar_collapsed:
            self.theme_button.setText(
                compact_text
            )
        else:
            self.theme_button.setText(
                full_text
            )

        self.theme_button.setToolTip(
            tooltip
        )

    def open_detail_tab(
        self,
        entity_type: str,
        entity_id: int,
    ) -> None:
        """
        Abre una tarea o meta en una pestaña.

        Si ya está abierta, no crea otra.
        """

        tab_key = (
            f"{entity_type}:{entity_id}"
        )

        # Buscar si ya existe.
        for index in range(
            1,
            self.workspace.count(),
        ):
            page = self.workspace.widget(index)

            if (
                page.property("detail_key")
                == tab_key
            ):
                self.workspace.setCurrentIndex(
                    index
                )
                return

        detail_page = DetailPage(
            db=self.db,
            entity_type=entity_type,
            entity_id=entity_id,
            parent=self.workspace,
        )

        detail_page.setProperty(
            "detail_key",
            tab_key,
        )

        detail_page.saved.connect(
            self.refresh_all
        )

        if entity_type == "task":
            data = self.db.get_task(entity_id)
            prefix = "Tarea"
        else:
            data = self.db.get_goal(entity_id)
            prefix = "Meta"

        title = (
            data.get("title", "Detalle")
            if data
            else "Detalle"
        )

        # Evita pestañas excesivamente anchas.
        if len(title) > 28:
            title = title[:25] + "..."

        index = self.workspace.addTab(
            detail_page,
            f"{prefix}: {title}",
        )

        self.workspace.setCurrentIndex(
            index
        )

    def close_workspace_tab(
        self,
        index: int,
    ) -> None:
        # Nunca cerrar Inicio.
        if index == 0:
            return

        page = self.workspace.widget(index)

        if (
            isinstance(page, DetailPage)
            and page.has_unsaved_changes()
        ):
            answer = QMessageBox.question(
                self,
                "Cambios sin guardar",
                (
                    "Esta pestaña tiene cambios sin guardar.\n\n"
                    "¿Cerrar de todos modos?"
                ),
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if (
                answer
                != QMessageBox.StandardButton.Yes
            ):
                return

        self.workspace.removeTab(index)

        if page is not None:
            page.deleteLater()

    def show_page(self, index: int) -> None:
        self.workspace.setCurrentIndex(0)

        self.stack.setCurrentIndex(index)

        page = self.pages[index]

        if hasattr(page, "refresh"):
            page.refresh()

    def refresh_all(self) -> None:
        for page in self.pages:
            if hasattr(page, "refresh"):
                page.refresh()

from __future__ import annotations

from string import Template


THEMES = {
    "dark": {
        "background": "#0D0F0C",
        "surface": "#151813",
        "surface_alt": "#1C1F19",
        "card": "#20231D",
        "sidebar": "#11130F",
        "input": "#161914",
        "border": "#3B3A31",
        "text": "#F7F4EA",
        "muted": "#AAA79D",
        "green": "#4F8B57",
        "green_hover": "#65A36D",
        "green_soft": "#243A27",
        "brown": "#76563D",
        "brown_hover": "#8A664B",
        "yellow": "#E8B949",
        "yellow_hover": "#F2C85F",
        "on_accent": "#15130B",
        "danger": "#8B493F",
        "danger_hover": "#A85A4F",
        "selection": "#385E3E",
        "table_alt": "#1A1D18",
        "scroll": "#4A463C",
    },
    "light": {
        "background": "#F5F1E6",
        "surface": "#FFFFFF",
        "surface_alt": "#EFE8D8",
        "card": "#FFFDF7",
        "sidebar": "#E7DECE",
        "input": "#FFFFFF",
        "border": "#C8BDAA",
        "text": "#181A16",
        "muted": "#6F6B62",
        "green": "#3F7348",
        "green_hover": "#315E3A",
        "green_soft": "#DDEBDD",
        "brown": "#79583F",
        "brown_hover": "#624731",
        "yellow": "#D7A62D",
        "yellow_hover": "#C3911D",
        "on_accent": "#17150F",
        "danger": "#A34D42",
        "danger_hover": "#873D35",
        "selection": "#CFE3D2",
        "table_alt": "#F1ECE2",
        "scroll": "#B7AB98",
    },
}


STYLE_TEMPLATE = Template(
    """
* {
    font-family: Inter, "Noto Sans", "Segoe UI", sans-serif;
    font-size: 14px;
}

/* Fondos principales.
   No usamos QWidget de forma global porque eso crea franjas
   detrás de etiquetas y textos. */
QMainWindow {
    background-color: $background;
    color: $text;
}

QDialog,
QMessageBox {
    background-color: $background;
    color: $text;
}

QStackedWidget,
QWidget#pageContent {
    background-color: $background;
}

/* Todas las etiquetas quedan transparentes. */
QLabel {
    background-color: transparent;
    border: none;
    color: $text;
}

QLabel#brandName {
    color: $green;
    font-size: 21px;
    font-weight: 800;
}

QLabel#pageTitle {
    color: $text;
    font-size: 26px;
    font-weight: 800;
}

QLabel#sectionTitle {
    color: $yellow;
    font-size: 17px;
    font-weight: 700;
}

QLabel#metricValue {
    color: $green;
    font-size: 25px;
    font-weight: 800;
}

QLabel#muted,
QLabel.muted {
    color: $muted;
}

/* Barra lateral */
QFrame#sidebar {
    background-color: $sidebar;
    border: none;
    border-right: 1px solid $border;
}

/* Tarjetas */
QFrame#card,
QFrame#metricCard,
QFrame#goalCard {
    background-color: $card;
    border: 1px solid $border;
    border-radius: 14px;
}

QFrame#taskRow {
    background-color: $surface_alt;
    border: 1px solid $border;
    border-radius: 10px;
}

/* Botones generales */
QPushButton {
    background-color: $brown;
    border: 1px solid $brown_hover;
    border-radius: 9px;
    color: #FFFFFF;
    padding: 9px 13px;
    font-weight: 650;
}

QPushButton:hover {
    background-color: $brown_hover;
    border-color: $yellow;
}

QPushButton:pressed {
    background-color: $surface_alt;
    color: $text;
}

QPushButton:disabled {
    background-color: $surface_alt;
    border-color: $border;
    color: $muted;
}

/* Botón principal */
QPushButton#primaryButton {
    background-color: $green;
    border-color: $green_hover;
    color: #FFFFFF;
}

QPushButton#primaryButton:hover {
    background-color: $green_hover;
    border-color: $yellow;
}

/* Botón eliminar */
QPushButton#dangerButton {
    background-color: $danger;
    border-color: $danger_hover;
    color: #FFFFFF;
}

QPushButton#dangerButton:hover {
    background-color: $danger_hover;
    border-color: $yellow;
}

/* Botón del tema */
QPushButton#themeButton {
    background-color: transparent;
    border: 1px solid $border;
    color: $text;
    text-align: left;
}

QPushButton#themeButton:hover {
    background-color: $green_soft;
    border-color: $yellow;
}

/* Botón para contraer menú */
QPushButton#sidebarToggle {
    background-color: transparent;
    border: 1px solid $border;
    color: $text;
    padding: 0;
    font-size: 20px;
    font-weight: 800;
}

QPushButton#sidebarToggle:hover {
    background-color: $green_soft;
    border-color: $yellow;
}

/* Navegación */
QPushButton#navButton {
    background-color: transparent;
    border: 1px solid transparent;
    color: $muted;
    padding: 11px 14px;
    text-align: left;
}

QPushButton#navButton:hover {
    background-color: $green_soft;
    border-color: $border;
    color: $text;
}

QPushButton#navButton:checked {
    background-color: $yellow;
    border-color: $brown;
    color: $on_accent;
}

QPushButton#navButton[compact="true"] {
    text-align: center;
    padding: 11px 0;
    font-size: 18px;
}

/* Campos */
QLineEdit,
QTextEdit,
QPlainTextEdit,
QComboBox,
QDateEdit,
QTimeEdit,
QSpinBox,
QDoubleSpinBox {
    background-color: $input;
    border: 1px solid $border;
    border-radius: 8px;
    color: $text;
    padding: 7px;
    selection-background-color: $green;
    selection-color: #FFFFFF;
}

QLineEdit:hover,
QTextEdit:hover,
QPlainTextEdit:hover,
QComboBox:hover,
QDateEdit:hover,
QTimeEdit:hover,
QSpinBox:hover,
QDoubleSpinBox:hover {
    border-color: $brown;
}

QLineEdit:focus,
QTextEdit:focus,
QPlainTextEdit:focus,
QComboBox:focus,
QDateEdit:focus,
QTimeEdit:focus,
QSpinBox:focus,
QDoubleSpinBox:focus {
    border: 2px solid $green;
}

QLineEdit:disabled,
QTextEdit:disabled,
QComboBox:disabled,
QDateEdit:disabled,
QTimeEdit:disabled,
QSpinBox:disabled,
QDoubleSpinBox:disabled {
    background-color: $surface_alt;
    color: $muted;
}

/* Lista desplegable de los ComboBox */
QComboBox QAbstractItemView {
    background-color: $surface;
    border: 1px solid $border;
    color: $text;
    selection-background-color: $green;
    selection-color: #FFFFFF;
    outline: none;
}

/* Tablas */
QTableWidget,
QTableView {
    background-color: $surface;
    alternate-background-color: $table_alt;
    border: 1px solid $border;
    border-radius: 10px;
    color: $text;
    gridline-color: $border;
    selection-background-color: $selection;
    selection-color: $text;
}

QTableWidget::item,
QTableView::item {
    background-color: transparent;
    padding: 5px;
}

QTableWidget::item:selected,
QTableView::item:selected {
    background-color: $selection;
    color: $text;
}

QHeaderView::section {
    background-color: $brown;
    border: none;
    border-right: 1px solid $border;
    border-bottom: 1px solid $border;
    color: #FFFFFF;
    padding: 9px;
    font-weight: 700;
}

QTableCornerButton::section {
    background-color: $brown;
    border: none;
    border-right: 1px solid $border;
    border-bottom: 1px solid $border;
}

/* Barra de progreso */
QProgressBar {
    background-color: $surface_alt;
    border: 1px solid $border;
    border-radius: 8px;
    color: $text;
    min-height: 18px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: $yellow;
    border-radius: 7px;
}

/* Calendario */
QCalendarWidget {
    background-color: $surface;
    border: 1px solid $border;
    border-radius: 10px;
    color: $text;
}

QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: $brown;
    border: none;
}

QCalendarWidget QToolButton {
    background-color: transparent;
    border: none;
    color: #FFFFFF;
    padding: 6px;
    font-weight: 700;
}

QCalendarWidget QToolButton:hover {
    background-color: $yellow;
    color: $on_accent;
}

QCalendarWidget QMenu {
    background-color: $surface;
    border: 1px solid $border;
    color: $text;
}

QCalendarWidget QMenu::item:selected {
    background-color: $green;
    color: #FFFFFF;
}

QCalendarWidget QSpinBox {
    background-color: $input;
    border: 1px solid $border;
    color: $text;
}

QCalendarWidget QAbstractItemView:enabled {
    background-color: $surface;
    alternate-background-color: $surface_alt;
    color: $text;
    selection-background-color: $green;
    selection-color: #FFFFFF;
}

QCalendarWidget QAbstractItemView:disabled {
    color: $muted;
}

/* Áreas con desplazamiento */
QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollArea QWidget {
    background-color: transparent;
}

/* Divisores adaptables */
QSplitter::handle {
    background-color: $border;
}

QSplitter::handle:hover {
    background-color: $yellow;
}

QSplitter::handle:horizontal {
    width: 5px;
}

QSplitter::handle:vertical {
    height: 5px;
}

/* Scroll vertical */
QScrollBar:vertical {
    background-color: $surface_alt;
    width: 12px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: $scroll;
    min-height: 30px;
    border-radius: 6px;
}

QScrollBar::handle:vertical:hover {
    background-color: $green;
}

/* Scroll horizontal */
QScrollBar:horizontal {
    background-color: $surface_alt;
    height: 12px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: $scroll;
    min-width: 30px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal:hover {
    background-color: $green;
}

QScrollBar::add-line,
QScrollBar::sub-line {
    width: 0;
    height: 0;
    background-color: transparent;
}

/* Separadores */
QFrame[frameShape="4"],
QFrame[frameShape="5"] {
    color: $border;
}

/* Textos emergentes */
QToolTip {
    background-color: $brown;
    border: 1px solid $yellow;
    color: #FFFFFF;
    padding: 5px;
}
/* Bento */

QFrame#bentoCard {
    background-color: $card;
    border: 1px solid $border;
    border-radius: 20px;
}

QWidget#bentoContent {
    background-color: transparent;
}

QLabel#bentoTitle {
    background-color: transparent;
    color: $text;
    font-size: 17px;
    font-weight: 750;
}

QLabel#bentoSubtitle {
    background-color: transparent;
    color: $muted;
    font-size: 12px;
}

QFrame#bentoCard QPushButton {
    min-height: 20px;
}

QFrame#bentoCard QTableWidget {
    border-radius: 12px;
}

QFrame#bentoCard QCalendarWidget {
    border-radius: 12px;
}

/* Pestañas de trabajo */

QTabWidget#workspaceTabs::pane {
    background-color: $background;
    border: none;
}

QTabWidget#workspaceTabs QTabBar::tab {
    background-color: $surface_alt;
    border: 1px solid $border;
    border-bottom: none;
    color: $muted;
    min-width: 120px;
    padding: 9px 14px;
    margin-right: 3px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QTabWidget#workspaceTabs QTabBar::tab:hover {
    background-color: $green_soft;
    color: $text;
}

QTabWidget#workspaceTabs QTabBar::tab:selected {
    background-color: $card;
    border-color: $green;
    color: $text;
}

QTextEdit#notesEditor {
    background-color: $input;
    border: 1px solid $border;
    border-radius: 12px;
    color: $text;
    padding: 14px;
    font-size: 15px;
}

QTextEdit#notesEditor:focus {
    border: 2px solid $green;
}
/* Contenido interno del Resumen */

QWidget#dashboardPanelContent {
    background-color: transparent;
}

QFrame#taskRow,
QFrame#goalProgressRow {
    background-color: $surface_alt;
    border: 1px solid $border;
    border-radius: 11px;
}

QFrame#taskRow:hover,
QFrame#goalProgressRow:hover {
    background-color: $green_soft;
    border-color: $green;
}

QLabel#dashboardTaskTitle,
QLabel#dashboardGoalTitle {
    background-color: transparent;
    color: $text;
    font-weight: 700;
}

QLabel#xpBadge {
    background-color: $yellow;
    border: 1px solid $brown;
    border-radius: 9px;
    color: $on_accent;
    padding: 5px 8px;
    font-weight: 800;
}

QLabel#goalPercentage {
    background-color: transparent;
    color: $yellow;
    font-size: 16px;
    font-weight: 800;
}

QFrame#goalProgressRow QProgressBar {
    min-height: 20px;
}
"""
)


def get_stylesheet(theme_name: str) -> str:
    """Devuelve el stylesheet correspondiente al tema seleccionado."""

    theme = THEMES.get(theme_name, THEMES["dark"])
    return STYLE_TEMPLATE.substitute(theme)
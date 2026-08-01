from __future__ import annotations

import sys

from PySide6.QtCore import QLocale, QSettings
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from paltaplanner.config import APP_ID, APP_NAME, APP_VERSION, logo_path
from paltaplanner.database import Database
from paltaplanner.ui.main_window import MainWindow
from paltaplanner.ui.styles import get_stylesheet
from paltaplanner.config import logo_path


def main() -> int:
    QLocale.setDefault(QLocale("es_CL"))

    app = QApplication(sys.argv)

    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("PaltaByte")
    app.setDesktopFileName(APP_ID)

    settings = QSettings("PaltaByte", "PaltaPlanner")

    current_theme = settings.value(
        "appearance/theme",
        "dark",
        type=str,
    )

    if current_theme not in {"dark", "light"}:
        current_theme = "dark"

    app.setStyleSheet(
        get_stylesheet(current_theme)
    )

    icon = logo_path()

    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))

    try:
        database = Database()
        window = MainWindow(database)
        window.show()

        return app.exec()

    except Exception as error:
        QMessageBox.critical(
            None,
            "PaltaPlanner no pudo iniciar",
            f"Ocurrió un error al iniciar la aplicación:\n\n{error}",
        )

        return 1

if __name__ == "__main__":
    raise SystemExit(main())

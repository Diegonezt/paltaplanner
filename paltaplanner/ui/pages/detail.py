from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ...database import Database


class DetailPage(QWidget):
    """
    Página editable para una tarea o una meta.

    entity_type:
        "task" para tareas.
        "goal" para metas.
    """

    saved = Signal()

    def __init__(
        self,
        db: Database,
        entity_type: str,
        entity_id: int,
        parent=None,
    ) -> None:
        super().__init__(parent)

        if entity_type not in {"task", "goal"}:
            raise ValueError(
                "entity_type debe ser 'task' o 'goal'"
            )

        self.db = db
        self.entity_type = entity_type
        self.entity_id = entity_id

        self._build_ui()
        self.load_data()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)

        root.setContentsMargins(
            28,
            24,
            28,
            28,
        )

        root.setSpacing(16)

        # ==========================================
        # Encabezado
        # ==========================================

        header = QHBoxLayout()

        header_text = QVBoxLayout()

        self.type_label = QLabel()
        self.type_label.setObjectName("muted")

        self.title_label = QLabel()
        self.title_label.setObjectName("pageTitle")
        self.title_label.setWordWrap(True)

        header_text.addWidget(
            self.type_label
        )

        header_text.addWidget(
            self.title_label
        )

        header.addLayout(
            header_text,
            1,
        )

        self.save_button = QPushButton(
            "Guardar notas"
        )

        self.save_button.setObjectName(
            "primaryButton"
        )

        self.save_button.clicked.connect(
            self.save
        )

        header.addWidget(
            self.save_button
        )

        root.addLayout(header)

        # ==========================================
        # Información del elemento
        # ==========================================

        info_card = QFrame()
        info_card.setObjectName("card")

        info_layout = QGridLayout(info_card)

        info_layout.setContentsMargins(
            18,
            16,
            18,
            16,
        )

        info_layout.setHorizontalSpacing(18)
        info_layout.setVerticalSpacing(10)

        self.first_label = QLabel()
        self.first_label.setObjectName("muted")

        self.first_value = QLabel()
        self.first_value.setWordWrap(True)

        self.second_label = QLabel()
        self.second_label.setObjectName("muted")

        self.second_value = QLabel()
        self.second_value.setWordWrap(True)

        self.third_label = QLabel()
        self.third_label.setObjectName("muted")

        self.third_value = QLabel()
        self.third_value.setWordWrap(True)

        info_layout.addWidget(
            self.first_label,
            0,
            0,
        )

        info_layout.addWidget(
            self.first_value,
            0,
            1,
        )

        info_layout.addWidget(
            self.second_label,
            1,
            0,
        )

        info_layout.addWidget(
            self.second_value,
            1,
            1,
        )

        info_layout.addWidget(
            self.third_label,
            2,
            0,
        )

        info_layout.addWidget(
            self.third_value,
            2,
            1,
        )

        info_layout.setColumnStretch(
            1,
            1,
        )

        root.addWidget(info_card)

        # ==========================================
        # Bloc de notas
        # ==========================================

        notes_title = QLabel("Notas")
        notes_title.setObjectName("sectionTitle")

        notes_help = QLabel(
            "Escribe ideas, enlaces, instrucciones, "
            "apuntes o cualquier información relacionada."
        )

        notes_help.setObjectName("muted")
        notes_help.setWordWrap(True)

        self.notes_editor = QTextEdit()

        self.notes_editor.setObjectName(
            "notesEditor"
        )

        self.notes_editor.setPlaceholderText(
            "Comienza a escribir aquí..."
        )

        self.notes_editor.setAcceptRichText(
            False
        )

        self.notes_editor.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        root.addWidget(notes_title)
        root.addWidget(notes_help)

        root.addWidget(
            self.notes_editor,
            1,
        )

        # Guardar con Ctrl+S.
        save_shortcut = QShortcut(
            QKeySequence.StandardKey.Save,
            self,
        )

        save_shortcut.activated.connect(
            self.save
        )

    def load_data(self) -> None:
        if self.entity_type == "task":
            data = self.db.get_task(
                self.entity_id
            )

            if not data:
                self._show_missing()
                return

            self.type_label.setText(
                "Tarea"
            )

            self.title_label.setText(
                data["title"]
            )

            self.first_label.setText(
                "Área"
            )

            self.first_value.setText(
                data.get("category") or "—"
            )

            self.second_label.setText(
                "Fecha"
            )

            due_time = (
                f" · {data['due_time']}"
                if data.get("due_time")
                else ""
            )

            self.second_value.setText(
                f"{data.get('due_date', '—')}"
                f"{due_time}"
            )

            self.third_label.setText(
                "Experiencia"
            )

            self.third_value.setText(
                f"{data.get('points', 0)} XP"
            )

        else:
            data = self.db.get_goal(
                self.entity_id
            )

            if not data:
                self._show_missing()
                return

            self.type_label.setText(
                "Meta"
            )

            self.title_label.setText(
                data["title"]
            )

            self.first_label.setText(
                "Periodo"
            )

            self.first_value.setText(
                data.get("period") or "—"
            )

            self.second_label.setText(
                "Área"
            )

            self.second_value.setText(
                data.get("category") or "—"
            )

            self.third_label.setText(
                "Fechas"
            )

            self.third_value.setText(
                f"{data.get('start_date', '—')} "
                f"al {data.get('end_date', '—')}"
            )

        self.notes_editor.setPlainText(
            data.get("description") or ""
        )

        # La pestaña recién abierta comienza
        # sin cambios pendientes.
        self.notes_editor.document().setModified(
            False
        )

    def save(self) -> None:
        description = (
            self.notes_editor
            .toPlainText()
            .strip()
        )

        if self.entity_type == "task":
            self.db.update_task_description(
                self.entity_id,
                description,
            )
        else:
            self.db.update_goal_description(
                self.entity_id,
                description,
            )

        self.notes_editor.document().setModified(
            False
        )

        self.saved.emit()

        QMessageBox.information(
            self,
            "Notas guardadas",
            "El texto se guardó correctamente.",
        )

    def has_unsaved_changes(self) -> bool:
        return (
            self.notes_editor
            .document()
            .isModified()
        )

    def _show_missing(self) -> None:
        self.title_label.setText(
            "Elemento no encontrado"
        )

        self.notes_editor.setEnabled(False)
        self.save_button.setEnabled(False)
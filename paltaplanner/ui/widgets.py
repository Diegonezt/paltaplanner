from __future__ import annotations

import random

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QPointF,
    QRectF,
    Qt,
    QVariantAnimation,
)

from PySide6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
    QHBoxLayout,
    QProgressBar,
)

class MetricCard(QFrame):
    def __init__(
    self,
    title: str,
    value: str = "0",
    subtitle: str = "",
    parent=None,
) -> None:
        super().__init__(parent)

        self.setObjectName("metricCard")
        self.setMinimumWidth(0)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(6)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("metricTitle")
        self.title_label.setWordWrap(True)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("metricValue")
        self.value_label.setWordWrap(True)

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("muted")
        self.subtitle_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.subtitle_label)
        layout.addStretch()

    def set_value(self, value: str, subtitle: str | None = None) -> None:
        self.value_label.setText(value)
        if subtitle is not None:
            self.subtitle_label.setText(subtitle)


class LevelCard(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumWidth(0)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(9)

        top = QHBoxLayout()
        self.level_label = QLabel("Nivel 1")
        self.level_label.setObjectName("sectionTitle")
        self.total_label = QLabel("0 XP total")
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.total_label.setObjectName("muted")
        top.addWidget(self.level_label)
        top.addStretch()
        top.addWidget(self.total_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.detail_label = QLabel("0 / 100 XP para el siguiente nivel")
        self.detail_label.setObjectName("muted")

        layout.addLayout(top)
        layout.addWidget(self.progress)
        layout.addWidget(self.detail_label)

    def set_state(self, *, level: int, total_xp: int, current: int, needed: int, percent: int) -> None:
        self.level_label.setText(f"Nivel {level}")
        self.total_label.setText(f"{total_xp} XP total")
        self.progress.setValue(percent)
        self.detail_label.setText(f"{current} / {needed} XP para el siguiente nivel")
class BentoCard(QFrame):
    """
    Tarjeta estilo Bento para PySide6.

    Incluye:
    - Bordes redondeados.
    - Estrellas decorativas.
    - Spotlight siguiendo al cursor.
    - Brillo animado al hacer hover.
    - Efecto circular al hacer clic.
    """

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        accent: str = "#E8B949",
        star_count: int = 12,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("bentoCard")
        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True,
        )

        self.setMouseTracking(True)
        self.setMinimumWidth(0)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self._accent = QColor(accent)
        self._hover_progress = 0.0
        self._ripple_progress = 1.0

        self._mouse_position = QPointF(
            self.width() / 2,
            self.height() / 2,
        )

        self._ripple_origin = QPointF(
            self.width() / 2,
            self.height() / 2,
        )

        # Posiciones proporcionales para que las estrellas
        # se adapten cuando la tarjeta cambia de tamaño.
        self._stars = [
            (
                random.random(),
                random.random(),
                random.uniform(0.4, 1.0),
            )
            for _ in range(star_count)
        ]

        self._hover_animation = QVariantAnimation(self)
        self._hover_animation.setDuration(220)
        self._hover_animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )
        self._hover_animation.valueChanged.connect(
            self._set_hover_progress
        )

        self._ripple_animation = QVariantAnimation(self)
        self._ripple_animation.setDuration(650)
        self._ripple_animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )
        self._ripple_animation.valueChanged.connect(
            self._set_ripple_progress
        )

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 18, 20, 18)
        self.main_layout.setSpacing(12)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("bentoTitle")
        self.title_label.setWordWrap(True)

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("bentoSubtitle")
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setVisible(bool(subtitle))

        self.content_widget = QWidget()
        self.content_widget.setObjectName("bentoContent")

        self.content_layout = QVBoxLayout(
            self.content_widget
        )
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(10)

        self.main_layout.addWidget(self.title_label)

        if subtitle:
            self.main_layout.addWidget(
                self.subtitle_label
            )

        self.main_layout.addWidget(
            self.content_widget,
            1,
        )

    def add_widget(
        self,
        widget: QWidget,
        stretch: int = 0,
    ) -> None:
        self.content_layout.addWidget(
            widget,
            stretch,
        )

        self._watch_mouse_events(widget)

    def add_layout(
        self,
        layout,
        stretch: int = 0,
    ) -> None:
        self.content_layout.addLayout(
            layout,
            stretch,
        )

        # Los widgets ya contenidos en el layout también
        # deben comunicar el movimiento del mouse.
        for index in range(layout.count()):
            item = layout.itemAt(index)
            widget = item.widget()

            if widget is not None:
                self._watch_mouse_events(widget)

    def _watch_mouse_events(
        self,
        widget: QWidget,
    ) -> None:
        """
        Permite que el spotlight funcione incluso cuando
        el cursor está sobre una tabla, botón o calendario.
        """

        widgets = [
            widget,
            *widget.findChildren(QWidget),
        ]

        for child in widgets:
            child.setMouseTracking(True)
            child.installEventFilter(self)

    def eventFilter(
        self,
        watched,
        event,
    ) -> bool:
        event_type = event.type()

        if event_type == QEvent.Type.MouseMove:
            try:
                point = watched.mapTo(
                    self,
                    event.position().toPoint(),
                )

                self._mouse_position = QPointF(point)
                self.update()

            except (AttributeError, TypeError):
                pass

        elif event_type == QEvent.Type.MouseButtonPress:
            try:
                point = watched.mapTo(
                    self,
                    event.position().toPoint(),
                )

                self._mouse_position = QPointF(point)
                self._start_ripple(QPointF(point))

            except (AttributeError, TypeError):
                pass

        return super().eventFilter(
            watched,
            event,
        )

    def enterEvent(self, event) -> None:
        self._animate_hover(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._animate_hover(0.0)
        super().leaveEvent(event)

    def mouseMoveEvent(self, event) -> None:
        self._mouse_position = event.position()
        self.update()

        super().mouseMoveEvent(event)

    def mousePressEvent(self, event) -> None:
        self._mouse_position = event.position()
        self._start_ripple(event.position())

        super().mousePressEvent(event)

    def _animate_hover(
        self,
        target: float,
    ) -> None:
        self._hover_animation.stop()

        self._hover_animation.setStartValue(
            self._hover_progress
        )
        self._hover_animation.setEndValue(target)

        self._hover_animation.start()

    def _set_hover_progress(
        self,
        value,
    ) -> None:
        self._hover_progress = float(value)
        self.update()

    def _start_ripple(
        self,
        origin: QPointF,
    ) -> None:
        self._ripple_origin = origin
        self._ripple_progress = 0.0

        self._ripple_animation.stop()
        self._ripple_animation.setStartValue(0.0)
        self._ripple_animation.setEndValue(1.0)
        self._ripple_animation.start()

    def _set_ripple_progress(
        self,
        value,
    ) -> None:
        self._ripple_progress = float(value)
        self.update()

    def paintEvent(self, event) -> None:
        # Primero Qt pinta el fondo definido en styles.py.
        super().paintEvent(event)

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing,
            True,
        )

        card_rect = QRectF(
            self.rect()
        ).adjusted(
            1.5,
            1.5,
            -1.5,
            -1.5,
        )

        card_path = QPainterPath()
        card_path.addRoundedRect(
            card_rect,
            19,
            19,
        )

        painter.setClipPath(card_path)

        # Estrellas.
        star_visibility = (
            0.20 + self._hover_progress * 0.80
        )

        for x_ratio, y_ratio, strength in self._stars:
            x = x_ratio * self.width()
            y = y_ratio * self.height()

            star_color = QColor(self._accent)
            star_color.setAlpha(
                int(
                    100
                    * strength
                    * star_visibility
                )
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(star_color)

            radius = 0.8 + strength * 0.8

            painter.drawEllipse(
                QPointF(x, y),
                radius,
                radius,
            )

        # Spotlight que sigue al mouse.
        if self._hover_progress > 0.01:
            glow_radius = max(
                self.width(),
                self.height(),
            ) * 0.75

            gradient = QRadialGradient(
                self._mouse_position,
                glow_radius,
            )

            center_color = QColor(self._accent)
            center_color.setAlpha(
                int(
                    55
                    * self._hover_progress
                )
            )

            middle_color = QColor(self._accent)
            middle_color.setAlpha(
                int(
                    22
                    * self._hover_progress
                )
            )

            transparent_color = QColor(self._accent)
            transparent_color.setAlpha(0)

            gradient.setColorAt(
                0.0,
                center_color,
            )
            gradient.setColorAt(
                0.38,
                middle_color,
            )
            gradient.setColorAt(
                1.0,
                transparent_color,
            )

            painter.fillPath(
                card_path,
                gradient,
            )

        # Efecto circular al hacer clic.
        if self._ripple_progress < 1.0:
            max_radius = max(
                self.width(),
                self.height(),
            ) * 1.2

            ripple_radius = (
                max_radius
                * self._ripple_progress
            )

            ripple_color = QColor(self._accent)
            ripple_color.setAlpha(
                int(
                    100
                    * (1.0 - self._ripple_progress)
                )
            )

            painter.setBrush(
                Qt.BrushStyle.NoBrush
            )
            painter.setPen(
                QPen(
                    ripple_color,
                    2.5,
                )
            )

            painter.drawEllipse(
                self._ripple_origin,
                ripple_radius,
                ripple_radius,
            )

        painter.setClipping(False)

        # Borde iluminado.
        border_color = QColor(self._accent)

        border_color.setAlpha(
            int(
                45
                + 175
                * self._hover_progress
            )
        )

        border_width = (
            1.0
            + 1.4
            * self._hover_progress
        )

        painter.setBrush(
            Qt.BrushStyle.NoBrush
        )

        painter.setPen(
            QPen(
                border_color,
                border_width,
            )
        )

        painter.drawRoundedRect(
            card_rect,
            19,
            19,
        )
"""Shared always-on-top floating window for the on-screen pads."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRectF, QSettings, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from app.ui.components.buttons import IconButton
from app.ui.theme import color, palette


class FloatingPad(QWidget):
    """Frameless, always-on-top panel that remembers where it was left."""

    def __init__(self, title: str, persist_key: str, parent: QWidget | None = None):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self._settings = QSettings("Amue", "AmueKeyFlow")
        self._persist_key = persist_key
        self._drag_from: QPoint | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 12, 14, 14)
        outer.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(6)
        self._title = QLabel(title)
        self._title.setObjectName("CardTitle")
        header.addWidget(self._title)
        header.addStretch(1)
        close_button = IconButton("close", size=24, icon_size=13, tooltip="Hide")
        close_button.clicked.connect(self.hide)
        header.addWidget(close_button)
        outer.addLayout(header)

        self.body = QVBoxLayout()
        self.body.setSpacing(8)
        outer.addLayout(self.body)

    # -- chrome ------------------------------------------------------------
    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(4.0, 4.0, -4.0, -4.0)
        painter.setBrush(QColor(p["panel"]))
        painter.setPen(QPen(color(p["white"], p["border_strong_alpha"]), 1))
        painter.drawRoundedRect(rect, 18, 18)
        painter.end()

    def mousePressEvent(self, event):  # noqa: N802
        if event.button() == Qt.LeftButton:
            self._drag_from = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):  # noqa: N802
        if self._drag_from is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_from)

    def mouseReleaseEvent(self, event):  # noqa: N802
        self._drag_from = None

    def keyPressEvent(self, event):  # noqa: N802
        if event.key() == Qt.Key_Escape:
            self.hide()
        else:
            super().keyPressEvent(event)

    # -- persistence -------------------------------------------------------
    def show_persisted(self) -> None:
        saved = self._settings.value(f"{self._persist_key}/pos")
        if saved is not None:
            self.move(saved)
        else:
            screen = self.screen()
            if screen is not None:
                area = screen.availableGeometry()
                self.move(area.right() - self.width() - 80, area.center().y() - self.height() // 2)
        self.show()
        self.raise_()
        self.activateWindow()

    def hideEvent(self, event):  # noqa: N802
        self._settings.setValue(f"{self._persist_key}/pos", self.pos())
        super().hideEvent(event)

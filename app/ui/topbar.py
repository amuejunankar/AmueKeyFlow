"""Page header: title, search, the global mappings switch and pause.

Window controls live in the sidebar's top-left corner, where macOS puts them,
so this bar stays a single calm row of page information and global actions.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from app.ui.components.buttons import make_button
from app.ui.components.toggle import ToggleSwitch
from app.ui.icons import icon_pixmap
from app.ui.theme import color, palette


class _PauseButton(QPushButton):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._paused = False
        self._hover = False
        self.setFixedSize(32, 32)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("QPushButton { background: transparent; border: none; padding: 0px; }")
        self.setToolTip("Pause mappings")

    def set_paused(self, paused: bool) -> None:
        self._paused = paused
        self.setToolTip("Resume mappings" if paused else "Pause mappings")
        self.update()

    def enterEvent(self, event):  # noqa: N802
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):  # noqa: N802
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        if self._hover:
            painter.setBrush(color(p["white"], 22))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 7, 7)
        tint = p["warning"] if self._paused else p["muted"]
        glyph = "play" if self._paused else "pause"
        painter.drawPixmap(8, 8, icon_pixmap(glyph, tint, 16, 1.8))
        painter.end()


class TopBar(QWidget):
    search_requested = Signal()
    mappings_toggled = Signal(bool)
    pause_clicked = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(86)
        self.setToolTip("Press ? for keyboard shortcuts")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(32, 22, 24, 14)
        layout.setSpacing(12)

        titles = QVBoxLayout()
        titles.setSpacing(2)
        self.title_label = QLabel("Dashboard")
        self.title_label.setObjectName("PageTitle")
        self.subtitle_label = QLabel("Overview of your keyboard workspace")
        self.subtitle_label.setObjectName("PageSubtitle")
        titles.addWidget(self.title_label)
        titles.addWidget(self.subtitle_label)
        layout.addLayout(titles)
        layout.addStretch(1)

        self.search_button = make_button("Jump to anything", "ghost", "search")
        self.search_button.setText("Jump to anything   Ctrl K")
        self.search_button.setToolTip("Pages, tools, mappings and actions (Ctrl+K)")
        self.search_button.setAccessibleName("Quick jump")
        self.search_button.clicked.connect(self.search_requested.emit)
        layout.addWidget(self.search_button)

        self.mappings_label = QLabel("Mappings")
        self.mappings_label.setProperty("muted", True)
        layout.addWidget(self.mappings_label)

        self.toggle = ToggleSwitch(True)
        self.toggle.setToolTip("Enable or disable all mappings globally")
        self.toggle.toggled.connect(self.mappings_toggled.emit)
        layout.addWidget(self.toggle)

        layout.addSpacing(2)
        self.pause_button = _PauseButton()
        self.pause_button.clicked.connect(self.pause_clicked.emit)
        layout.addWidget(self.pause_button)

    # -- responsive --------------------------------------------------------
    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        width = self.width()
        if width < 700:
            text = "Jump"
        elif width < 860:
            text = "Jump   Ctrl K"
        else:
            text = "Jump to anything   Ctrl K"
        if self.search_button.text() != text:
            self.search_button.setText(text)
        self.mappings_label.setVisible(width >= 620)

    # -- state -------------------------------------------------------------
    def set_page(self, title: str, subtitle: str) -> None:
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)

    def set_mappings_enabled(self, enabled: bool) -> None:
        self.toggle.blockSignals(True)
        self.toggle.setChecked(enabled, animate=False)
        self.toggle.blockSignals(False)
        self.mappings_label.setText("Mappings" if enabled else "Mappings off")

    def set_paused(self, paused: bool) -> None:
        self.pause_button.set_paused(paused)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(QPen(color(p["white"], p["border_alpha"]), 1))
        painter.drawLine(0, self.height() - 1, self.width(), self.height() - 1)
        painter.end()

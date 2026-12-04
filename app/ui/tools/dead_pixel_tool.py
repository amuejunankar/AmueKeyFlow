"""Dead pixel test: full-screen solid colours."""

from __future__ import annotations

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QCursor, QGuiApplication, QPainter
from PySide6.QtWidgets import QWidget

from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import hint, row

COLORS: tuple[tuple[str, str], ...] = (
    ("White", "#FFFFFF"),
    ("Black", "#000000"),
    ("Red", "#FF0000"),
    ("Green", "#00FF00"),
    ("Blue", "#0000FF"),
    ("Cyan", "#00FFFF"),
    ("Magenta", "#FF00FF"),
    ("Yellow", "#FFFF00"),
    ("Grey", "#808080"),
    ("Dark grey", "#202020"),
)


class ColorTestWindow(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint)
        self._index = 0
        self.setCursor(Qt.BlankCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setStyleSheet("background: black;")
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        if screen is not None:
            self.setScreen(screen)
            self.setGeometry(screen.geometry())

    def show_on_screen(self) -> None:
        self._index = 0
        self.showFullScreen()
        self.raise_()
        self.activateWindow()
        self.setFocus()

    def paintEvent(self, event):  # noqa: N802
        name, value = COLORS[self._index]
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(value))
        colour = QColor(value)
        light = colour.lightness() > 128
        painter.setPen(QColor(0, 0, 0, 90) if light else QColor(255, 255, 255, 60))
        painter.drawText(
            QRect(14, 10, self.width() - 28, 20),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"{name} · {self._index + 1}/{len(COLORS)} · ←/→ change · Esc exit",
        )
        painter.end()

    def keyPressEvent(self, event):  # noqa: N802
        key = event.key()
        if key == Qt.Key_Escape:
            self.close()
        elif key in (Qt.Key_Right, Qt.Key_Down, Qt.Key_Space):
            self._index = (self._index + 1) % len(COLORS)
            self.update()
        elif key in (Qt.Key_Left, Qt.Key_Up):
            self._index = (self._index - 1) % len(COLORS)
            self.update()
        else:
            super().keyPressEvent(event)

    def mouseReleaseEvent(self, event):  # noqa: N802
        self._index = (self._index + 1) % len(COLORS)
        self.update()


class DeadPixelTool(ScrollPage):
    title = "Dead Pixel Test"
    subtitle = "Full-screen solid colours for checking a display"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._window: ColorTestWindow | None = None

        card = SectionCard("Display test", "Look for stuck or dead pixels and backlight bleed")
        start = make_button("Start test", "primary", "play")
        start.clicked.connect(self._start)
        card.body.addWidget(row(start, hint(f"{len(COLORS)} colours · opens on the screen under the mouse")))
        card.body.addWidget(hint("← and → step through the colours. Esc or a click on the window closes it."))
        card.body.addWidget(
            hint("Clean the screen first: dust looks exactly like a dead pixel at arm's length.")
        )
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

    def _start(self) -> None:
        if self._window is None:
            self._window = ColorTestWindow()
        self._window.show_on_screen()

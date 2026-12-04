"""Keyboard latency: approximate key event to painted frame time."""

from __future__ import annotations

import time

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import hint, row
from app.ui.theme import color, palette


class LatencyCanvas(QWidget):
    """Times the gap between a key event and the frame that answers it."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setMinimumHeight(220)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self._started = 0.0
        self._armed = False
        self.samples: list[float] = []

    def reset(self) -> None:
        self.samples.clear()
        self._armed = False
        self.update()

    def keyPressEvent(self, event):  # noqa: N802
        if event.isAutoRepeat():
            return
        self._started = time.perf_counter()
        self._armed = True
        self.update()

    def mousePressEvent(self, event):  # noqa: N802
        self.setFocus()
        super().mousePressEvent(event)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        awake = self._armed
        if awake:
            elapsed = (time.perf_counter() - self._started) * 1000.0
            self.samples.append(elapsed)
            self._armed = False

        accent = p["accent"]["primary"]
        painter.setBrush(QColor(p["surface"]) if awake else QColor(p["panel_alt"]))
        painter.setPen(QPen(color(accent if awake else p["white"], 200 if awake else p["border_alpha"]), 1))
        painter.drawRoundedRect(rect, 16, 16)

        big = QFont(self.font())
        big.setPointSizeF(19.0)
        big.setWeight(QFont.DemiBold)
        small = QFont(self.font())
        small.setPointSizeF(9.2)

        if self.samples:
            painter.setFont(big)
            painter.setPen(QColor(p["text"]))
            painter.drawText(
                QRectF(rect.left(), rect.top() + 34, rect.width(), 44),
                Qt.AlignCenter,
                f"{self.samples[-1]:.1f} ms",
            )
            painter.setFont(small)
            painter.setPen(QColor(p["muted"]))
            painter.drawText(
                QRectF(rect.left(), rect.top() + 84, rect.width(), 18),
                Qt.AlignCenter,
                "key event → frame painted",
            )
            painter.drawText(
                QRectF(rect.left(), rect.top() + 112, rect.width(), 18),
                Qt.AlignCenter,
                f"avg {sum(self.samples) / len(self.samples):.1f} · "
                f"min {min(self.samples):.1f} · max {max(self.samples):.1f} ms · "
                f"{len(self.samples)} presses",
            )
        else:
            painter.setFont(small)
            painter.setPen(QColor(p["muted"]))
            painter.drawText(rect, Qt.AlignCenter, "Click here, then press any key")
        painter.end()


class LatencyTool(ScrollPage):
    title = "Keyboard Latency"
    subtitle = "Measure how long a keypress takes to reach the screen"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        card = SectionCard("Measurement", "Press the same key at least ten times")
        self.canvas = LatencyCanvas()
        card.body.addWidget(self.canvas)

        reset_button = make_button("Reset", "default")
        reset_button.clicked.connect(self.canvas.reset)
        card.add_trailing(reset_button)
        card.body.addWidget(
            row(
                hint("This is the app's own key-to-paint time. Your keyboard's own scan and USB latency happens earlier and cannot be measured in software."),
            )
        )
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

    def on_shown(self) -> None:
        self.canvas.setFocus()

"""Countdown timer page plus the always-on-top floating timer."""

from __future__ import annotations

import time

from PySide6.QtCore import QObject, QPoint, QRectF, QSize, Qt, QTimer, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QSpinBox,
    QWidget,
)

from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.theme import color, palette
from app.ui.tools.common import hint


def format_ms(milliseconds: int) -> str:
    total = max(0, int(milliseconds)) // 1000
    hours, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


class CountdownTimer(QObject):
    """One countdown shared by the page and the floating window."""

    changed = Signal(int, int)  # remaining ms, total ms
    finished = Signal()

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._total_ms = 5 * 60 * 1000
        self._remaining_ms = self._total_ms
        self._running = False
        self._last = time.monotonic()
        self._ticker = QTimer(self)
        self._ticker.setInterval(100)
        self._ticker.timeout.connect(self._tick)

    @property
    def running(self) -> bool:
        return self._running

    @property
    def total_ms(self) -> int:
        return self._total_ms

    @property
    def remaining_ms(self) -> int:
        return self._remaining_ms

    def text(self) -> str:
        return format_ms(self._remaining_ms)

    def set_minutes(self, minutes: float) -> None:
        self._total_ms = max(1000, int(float(minutes) * 60_000))
        self._remaining_ms = self._total_ms
        self._emit()

    def start(self) -> None:
        if self._remaining_ms <= 0:
            self._remaining_ms = self._total_ms
        self._running = True
        self._last = time.monotonic()
        self._ticker.start()
        self._emit()

    def pause(self) -> None:
        self._running = False
        self._ticker.stop()
        self._emit()

    def toggle(self) -> None:
        if self._running:
            self.pause()
        else:
            self.start()

    def reset(self) -> None:
        self._running = False
        self._ticker.stop()
        self._remaining_ms = self._total_ms
        self._emit()

    def _emit(self) -> None:
        self.changed.emit(self._remaining_ms, self._total_ms)

    def _tick(self) -> None:
        now = time.monotonic()
        self._remaining_ms = max(0, self._remaining_ms - int((now - self._last) * 1000))
        self._last = now
        self._emit()
        if self._remaining_ms <= 0:
            self._running = False
            self._ticker.stop()
            self.finished.emit()


class FloatingTimer(QWidget):
    """Frameless, always-on-top countdown card."""

    WIDTH = 236
    HEIGHT = 128

    def __init__(self, countdown: CountdownTimer, parent: QWidget | None = None):
        super().__init__(
            None,
            Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus,
        )
        self.countdown = countdown
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(self.WIDTH, self.HEIGHT)
        self.setWindowTitle("Floating timer")
        self._drag_origin: QPoint | None = None
        self._moved = False
        self._remaining = countdown.remaining_ms
        self._total = max(1, countdown.total_ms)
        self._done = False
        self._hover = False
        self.setMouseTracking(True)

        self._flash = QVariantAnimation(self)
        self._flash.setStartValue(1.0)
        self._flash.setKeyValueAt(0.5, 0.25)
        self._flash.setEndValue(1.0)
        self._flash.setDuration(900)
        self._flash.setLoopCount(3)
        self._flash.valueChanged.connect(lambda value: self.setWindowOpacity(float(value)))

        countdown.changed.connect(self._on_changed)
        countdown.finished.connect(self._on_finished)

    # -- state -------------------------------------------------------------
    def _on_changed(self, remaining: int, total: int) -> None:
        if total:
            self._total = total
        self._remaining = remaining
        self._done = False
        self.update()

    def _on_finished(self) -> None:
        self._done = True
        QApplication.beep()
        self.update()
        self._flash.start()

    def show_near_corner(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self.move(
                area.right() - self.WIDTH - 28,
                area.bottom() - self.HEIGHT - 28,
            )
        self.show()
        self.raise_()

    # -- interaction -------------------------------------------------------
    def mousePressEvent(self, event):  # noqa: N802
        if event.button() == Qt.LeftButton:
            self._drag_origin = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self._moved = False
            event.accept()

    def mouseMoveEvent(self, event):  # noqa: N802
        if self._drag_origin is not None:
            self._moved = True
            self.move(event.globalPosition().toPoint() - self._drag_origin)
            event.accept()

    def mouseReleaseEvent(self, event):  # noqa: N802
        if event.button() == Qt.LeftButton:
            origin, self._drag_origin = self._drag_origin, None
            if origin is not None and not self._moved:
                local = event.position()
                if local.x() >= self.WIDTH - 30 and local.y() <= 30:
                    self.hide()
                else:
                    self.countdown.toggle()
            event.accept()

    def enterEvent(self, event):  # noqa: N802
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):  # noqa: N802
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def keyPressEvent(self, event):  # noqa: N802
        if event.key() == Qt.Key_Escape:
            self.hide()
        else:
            super().keyPressEvent(event)

    # -- painting ----------------------------------------------------------
    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setBrush(QColor(p["card"]))
        painter.setPen(QPen(color(p["white"], p["border_alpha"]), 1))
        painter.drawRoundedRect(rect, 14, 14)

        font = QFont(self.font())
        font.setPointSizeF(30)
        font.setWeight(QFont.DemiBold)
        painter.setFont(font)
        painter.setPen(color(p["text"]))
        painter.drawText(
            QRectF(14, 22, self.WIDTH - 28, 52),
            Qt.AlignCenter,
            "00:00" if self._done else format_ms(self._remaining),
        )

        small = QFont(self.font())
        small.setPointSizeF(9.5)
        painter.setFont(small)
        painter.setPen(color(p["muted"]))
        status = (
            "Time is up"
            if self._done
            else ("Click to pause" if self.countdown.running else "Click to start")
        )
        painter.drawText(QRectF(14, 74, self.WIDTH - 28, 18), Qt.AlignCenter, status)

        track = QRectF(16, self.HEIGHT - 22, self.WIDTH - 32, 4)
        painter.setPen(Qt.NoPen)
        painter.setBrush(color(p["white"], 30))
        painter.drawRoundedRect(track, 2, 2)
        ratio = 0 if self._total <= 0 else max(0.0, min(1.0, self._remaining / self._total))
        if ratio > 0:
            painter.setBrush(color(p["accent"]["primary"], 235))
            painter.drawRoundedRect(
                QRectF(track.left(), track.top(), max(4.0, track.width() * ratio), track.height()),
                2,
                2,
            )

        if self._hover:
            painter.setPen(QPen(color(p["muted"]), 1.4, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(self.WIDTH - 22, 12, self.WIDTH - 12, 22)
            painter.drawLine(self.WIDTH - 12, 12, self.WIDTH - 22, 22)
        painter.end()

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(self.WIDTH, self.HEIGHT)


class TimerTool(ScrollPage):
    title = "Floating Timer"
    subtitle = "A countdown that stays above other windows"

    PRESETS = (("1 min", 1), ("5 min", 5), ("10 min", 10), ("25 min", 25))

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self.countdown = CountdownTimer(self)
        self.floating: FloatingTimer | None = None

        card = SectionCard("Countdown", "Stays on top while it runs")
        self.time_label = QLabel("05:00")
        self.time_label.setObjectName("StatValue")
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setStyleSheet("font-size: 52px; font-weight: 600;")
        card.body.addWidget(self.time_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1000)
        self.progress.setTextVisible(False)
        card.body.addWidget(self.progress)

        presets = QGridLayout()
        presets.setSpacing(8)
        for index, (label, minutes) in enumerate(self.PRESETS):
            button = make_button(label, "ghost")
            button.clicked.connect(lambda _=False, value=minutes: self._apply_preset(value))
            presets.addWidget(button, 0, index)
        card.body.addLayout(presets)

        custom = QHBoxLayout()
        custom.setSpacing(8)
        custom.addWidget(QLabel("Custom"))
        self.minutes = QSpinBox()
        self.minutes.setRange(1, 720)
        self.minutes.setSuffix(" min")
        self.minutes.setValue(5)
        self.minutes.setFixedWidth(104)
        self.minutes.valueChanged.connect(self._apply_preset)
        custom.addWidget(self.minutes)
        custom.addStretch(1)
        card.body.addLayout(custom)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.start_button = make_button("Start", "primary", "play")
        self.start_button.clicked.connect(self._toggle)
        actions.addWidget(self.start_button)
        reset = make_button("Reset", "ghost")
        reset.clicked.connect(self._reset)
        actions.addWidget(reset)
        self.float_button = make_button("Show floating timer", "ghost")
        self.float_button.clicked.connect(self._toggle_floating)
        actions.addWidget(self.float_button)
        actions.addStretch(1)
        card.body.addLayout(actions)

        card.body.addWidget(
            hint(
                "The floating timer can be dragged anywhere. Click it to pause or resume, "
                "click the cross to close it, or press Esc."
            )
        )
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

        self.countdown.changed.connect(self._on_changed)
        self.countdown.finished.connect(self._on_finished)
        self._on_changed(self.countdown.remaining_ms, self.countdown.total_ms)

    # -- actions -----------------------------------------------------------
    def _apply_preset(self, minutes: int) -> None:
        if self.minutes.value() != int(minutes):
            self.minutes.blockSignals(True)
            self.minutes.setValue(int(minutes))
            self.minutes.blockSignals(False)
        self.countdown.reset()
        self.countdown.set_minutes(minutes)

    def _toggle(self) -> None:
        self.countdown.toggle()
        if self.countdown.running:
            self._ensure_floating()

    def _reset(self) -> None:
        self.countdown.reset()

    def _ensure_floating(self) -> None:
        if self.floating is None:
            self.floating = FloatingTimer(self.countdown)
        self.floating.show_near_corner()

    def _toggle_floating(self) -> None:
        if self.floating is not None and self.floating.isVisible():
            self.floating.hide()
            self.float_button.setText("Show floating timer")
            return
        self._ensure_floating()
        self.float_button.setText("Hide floating timer")

    # -- state -------------------------------------------------------------
    def _on_changed(self, remaining: int, total: int) -> None:
        self.time_label.setText(format_ms(remaining))
        total = max(1, total)
        self.progress.setValue(int((1 - remaining / total) * 1000))
        self.start_button.setText("Pause" if self.countdown.running else "Start")

    def _on_finished(self) -> None:
        self.progress.setValue(1000)
        self.start_button.setText("Start")

    def refresh(self) -> None:
        self._on_changed(self.countdown.remaining_ms, self.countdown.total_ms)

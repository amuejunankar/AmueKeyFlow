"""Controller tester: reads XInput pads and shows sticks, triggers and deadzones."""

from __future__ import annotations

import ctypes
import sys

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QGridLayout, QSlider, QWidget

from app.ui.base_page import ScrollPage
from app.ui.components.cards import SectionCard
from app.ui.tools.common import hint, row
from app.ui.theme import color, palette

BUTTON_FLAGS = (
    ("A", 0x1000),
    ("B", 0x2000),
    ("X", 0x4000),
    ("Y", 0x8000),
    ("LB", 0x0100),
    ("RB", 0x0200),
    ("Back", 0x0020),
    ("Start", 0x0010),
    ("LS", 0x0040),
    ("RS", 0x0080),
    ("Up", 0x0001),
    ("Down", 0x0002),
    ("Left", 0x0004),
    ("Right", 0x0008),
)

if sys.platform == "win32":  # pragma: no cover - Windows only
    import ctypes.wintypes as wt

    class _GAMEPAD(ctypes.Structure):
        _fields_ = [
            ("wButtons", wt.WORD),
            ("bLeftTrigger", wt.BYTE),
            ("bRightTrigger", wt.BYTE),
            ("sThumbLX", wt.SHORT),
            ("sThumbLY", wt.SHORT),
            ("sThumbRX", wt.SHORT),
            ("sThumbRY", wt.SHORT),
        ]

    class _STATE(ctypes.Structure):
        _fields_ = [("dwPacketNumber", wt.DWORD), ("Gamepad", _GAMEPAD)]

    def _load_xinput():
        for name in ("xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll"):
            try:
                return ctypes.WinDLL(name)
            except OSError:
                continue
        return None

    _XINPUT = _load_xinput()
else:
    _XINPUT = None


def read_pads() -> list[dict | None]:
    """One dict per XInput slot, ``None`` for an empty slot."""
    if _XINPUT is None:
        return [None, None, None, None]
    pads: list[dict | None] = []
    for index in range(4):
        state = _STATE()
        if _XINPUT.XInputGetState(index, ctypes.byref(state)) != 0:
            pads.append(None)
            continue
        pad = state.Gamepad
        pads.append(
            {
                "index": index,
                "buttons": int(pad.wButtons),
                "left_trigger": int(pad.bLeftTrigger),
                "right_trigger": int(pad.bRightTrigger),
                "left": (int(pad.sThumbLX), int(pad.sThumbLY)),
                "right": (int(pad.sThumbRX), int(pad.sThumbRY)),
            }
        )
    return pads


class PadView(QWidget):
    """One slot: sticks with a deadzone ring, trigger bars, button chips."""

    def __init__(self, deadzone_percent: int = 12, parent: QWidget | None = None):
        super().__init__(parent)
        self.data: dict | None = None
        self.deadzone = deadzone_percent / 100.0
        self.setMinimumHeight(196)
        self.setMinimumWidth(260)

    def set_data(self, data: dict | None) -> None:
        self.data = data
        self.update()

    def set_deadzone(self, percent: int) -> None:
        self.deadzone = percent / 100.0
        self.update()

    # -- painting ----------------------------------------------------------
    def _stick(self, painter, centre: QPointF, radius: float, axes: tuple[int, int], label: str, font: QFont) -> None:
        p = palette()
        painter.setPen(QPen(color(p["white"], p["border_strong_alpha"]), 1))
        painter.setBrush(QColor(p["surface"]))
        painter.drawEllipse(centre, radius, radius)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(color(p["danger"], 150), 1, Qt.DashLine))
        painter.drawEllipse(centre, radius * self.deadzone, radius * self.deadzone)
        if self.data is not None:
            x = max(-1.0, min(1.0, axes[0] / 32767.0))
            y = max(-1.0, min(1.0, axes[1] / 32767.0))
            magnitude = (x * x + y * y) ** 0.5
            tint = p["accent"]["primary"] if magnitude > self.deadzone else p["faint"]
            painter.setBrush(color(tint, 235))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(
                QPointF(centre.x() + x * radius * 0.78, centre.y() - y * radius * 0.78),
                5.5,
                5.5,
            )
        painter.setPen(QColor(p["muted"]))
        painter.setFont(font)
        painter.drawText(
            QRectF(centre.x() - radius, centre.y() + radius + 3, radius * 2, 15),
            Qt.AlignHCenter | Qt.AlignTop,
            label,
        )

    def _trigger(self, painter, rect: QRectF, value: int, label: str, font: QFont) -> None:
        p = palette()
        painter.setBrush(QColor(p["surface"]))
        painter.setPen(QPen(color(p["white"], p["border_alpha"]), 1))
        painter.drawRoundedRect(rect, 4, 4)
        filled = rect.adjusted(0, 0, 0, 0)
        filled.setWidth(rect.width() * max(0.0, min(1.0, value / 255.0)))
        if filled.width() > 1:
            painter.setBrush(QColor(p["accent"]["primary"]))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(filled, 4, 4)
        painter.setPen(QColor(p["muted"]))
        painter.setFont(font)
        painter.drawText(
            QRectF(rect.left(), rect.top() - 15, rect.width(), 14),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"{label} {value}",
        )

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setBrush(QColor(p["panel_alt"]))
        painter.setPen(QPen(color(p["white"], p["border_alpha"]), 1))
        painter.drawRoundedRect(rect, 14, 14)

        small = QFont(self.font())
        small.setPointSizeF(8.4)
        painter.setFont(small)
        if self.data is None:
            painter.setPen(QColor(p["faint"]))
            painter.drawText(rect, Qt.AlignCenter, "No controller")
            painter.end()
            return

        title = QFont(self.font())
        title.setPointSizeF(9.4)
        title.setWeight(QFont.DemiBold)
        painter.setFont(title)
        painter.setPen(QColor(p["text"]))
        painter.drawText(
            QRectF(rect.left() + 12, rect.top() + 8, rect.width() - 24, 18),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"Controller {self.data['index'] + 1}",
        )

        width = rect.width()
        height = rect.height()
        radius = max(22.0, min(width * 0.075, height * 0.20))
        self._stick(painter, QPointF(width * 0.17, height * 0.42), radius, self.data["left"], "Left", small)
        self._stick(painter, QPointF(width * 0.42, height * 0.42), radius, self.data["right"], "Right", small)

        bar_left = width * 0.62
        bar_width = width * 0.32
        self._trigger(painter, QRectF(bar_left, height * 0.33, bar_width, 8), self.data["left_trigger"], "LT", small)
        self._trigger(painter, QRectF(bar_left, height * 0.55, bar_width, 8), self.data["right_trigger"], "RT", small)

        columns = 7
        gap = 4.0
        chip_width = (width - 24 - gap * (columns - 1)) / columns
        chip_height = 18.0
        top = height - 26 - chip_height * 2 - gap
        for index, (name, flag) in enumerate(BUTTON_FLAGS):
            row_index, column_index = divmod(index, columns)
            chip = QRectF(
                12 + column_index * (chip_width + gap),
                top + row_index * (chip_height + gap),
                chip_width,
                chip_height,
            )
            pressed = bool(self.data["buttons"] & flag)
            painter.setBrush(QColor(p["accent"]["primary"]) if pressed else QColor(p["surface"]))
            painter.setPen(Qt.NoPen if pressed else QPen(color(p["white"], p["border_alpha"]), 1))
            painter.drawRoundedRect(chip, 6, 6)
            painter.setPen(QColor(p["accent_text"]) if pressed else QColor(p["muted"]))
            painter.setFont(small)
            painter.drawText(chip, Qt.AlignCenter, name)
        painter.end()


class ControllerTool(ScrollPage):
    title = "Controller Tester"
    subtitle = "Live gamepad inputs, sticks and deadzones"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        card = SectionCard("Gamepads", "XInput — Xbox-compatible controllers")

        self.deadzone_slider = QSlider(Qt.Horizontal)
        self.deadzone_slider.setRange(0, 40)
        self.deadzone_slider.setValue(12)
        self.deadzone_slider.setFixedWidth(180)
        self.deadzone_slider.valueChanged.connect(self._on_deadzone)
        card.body.addWidget(row(hint("Deadzone"), self.deadzone_slider, hint("12%")))

        host = QWidget()
        grid = QGridLayout(host)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(10)
        self.views: list[PadView] = []
        for index in range(4):
            view = PadView(self.deadzone_slider.value())
            self.views.append(view)
            grid.addWidget(view, index // 2, index % 2)
        card.body.addWidget(host)
        card.body.addWidget(
            hint("The dashed ring is the deadzone. Values below it are ignored by most games.")
        )
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._poll)
        self._poll()

    def _on_deadzone(self, value: int) -> None:
        for view in self.views:
            view.set_deadzone(value)

    def _poll(self) -> None:
        if not self.isVisible():
            return
        for view, data in zip(self.views, read_pads()):
            view.set_data(data)

    def refresh(self) -> None:
        self._poll()

    def on_shown(self) -> None:
        self._poll()
        self._timer.start()

    def hideEvent(self, event):  # noqa: N802
        self._timer.stop()
        super().hideEvent(event)

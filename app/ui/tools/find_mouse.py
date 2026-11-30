"""Find My Mouse: dims the desktop and spotlights the cursor."""

from __future__ import annotations

import ctypes
import logging
import sys

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QCursor, QFont, QGuiApplication, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QSlider, QVBoxLayout, QWidget

from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.theme import color, palette
from app.ui.tools.common import field_label, hint

log = logging.getLogger(__name__)

_HOTKEY_MODS = 0x0001 | 0x0002  # Alt + Ctrl
_HOTKEY_VK = 0x4D  # M
_HOTKEY_ID = 0xB001


class CursorSpotlight(QWidget):
    """Full-desktop overlay with an animated spotlight on the pointer."""

    MODES = ("Spotlight", "Rings", "Crosshair")

    def __init__(self, mode: str = "Spotlight", seconds: float = 2.0, dim: float = 0.8):
        super().__init__(
            None,
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool,
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setFocusPolicy(Qt.StrongFocus)
        self._mode = mode
        self._dim = max(0.0, min(1.0, dim))
        self._phase = 0.0

        screen = QGuiApplication.primaryScreen()
        geometry = screen.virtualGeometry() if screen is not None else QRectF(0, 0, 800, 600).toRect()
        self.setGeometry(geometry)

        self._animation = QVariantAnimation(self)
        self._animation.setStartValue(0.0)
        self._animation.setEndValue(1.0)
        self._animation.setDuration(max(600, int(seconds * 1000)))
        self._animation.valueChanged.connect(self._on_phase)
        self._animation.finished.connect(self.close)

    def start(self) -> None:
        self.show()
        self.raise_()
        self.activateWindow()
        self.setFocus(Qt.OtherFocusReason)
        self._animation.start()

    def _on_phase(self, value) -> None:
        self._phase = float(value)
        self.update()

    def keyPressEvent(self, event):  # noqa: N802
        self.close()

    def mousePressEvent(self, event):  # noqa: N802
        self.close()

    # -- painting ----------------------------------------------------------
    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        cursor = self.mapFromGlobal(QCursor.pos())
        center = QPointF(float(cursor.x()), float(cursor.y()))
        accent = p["accent"]["primary"]
        base_radius = 78.0 * (0.85 + 0.3 * self._phase)

        if self._mode != "Rings":
            painter.fillRect(self.rect(), QColor(0, 0, 0, int(190 * self._dim)))
            if self._mode == "Spotlight":
                hole = base_radius + 110 * self._phase
                painter.setCompositionMode(QPainter.CompositionMode_DestinationOut)
                gradient = QRadialGradient(center, hole)
                gradient.setColorAt(0.0, QColor(0, 0, 0, 255))
                gradient.setColorAt(0.55, QColor(0, 0, 0, 240))
                gradient.setColorAt(1.0, QColor(0, 0, 0, 0))
                painter.setBrush(gradient)
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(center, hole, hole)
                painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
        else:
            painter.fillRect(self.rect(), QColor(0, 0, 0, int(90 * self._dim)))

        if self._mode == "Crosshair":
            span = 240 * (0.6 + self._phase)
            pen = QPen(color(accent, 220), 2.0)
            painter.setPen(pen)
            painter.drawLine(
                QPointF(center.x() - span, center.y()), QPointF(center.x() + span, center.y())
            )
            painter.drawLine(
                QPointF(center.x(), center.y() - span), QPointF(center.x(), center.y() + span)
            )
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(center, base_radius * 0.6, base_radius * 0.6)
        else:
            for index in range(3):
                phase = ((self._phase * 1.6) + index / 3.0) % 1.0
                radius = base_radius + phase * 190
                alpha = int(220 * (1.0 - phase))
                painter.setPen(QPen(color(accent, alpha), 2.2))
                painter.setBrush(Qt.NoBrush)
                painter.drawEllipse(center, radius, radius)

        font = QFont(self.font())
        font.setPointSizeF(10)
        painter.setFont(font)
        painter.setPen(QColor(255, 255, 255, 170))
        painter.drawText(
            QRectF(0, self.height() - 54, self.width(), 24),
            Qt.AlignHCenter | Qt.AlignVCenter,
            "Press any key or click to dismiss",
        )
        painter.end()


class _HotkeyWindow(QWidget):
    """Hidden 1x1 window that receives a global WM_HOTKEY."""

    pressed = Signal()

    def __init__(self, modifiers: int, virtual_key: int):
        super().__init__(None, Qt.Tool)
        self.setAttribute(Qt.WA_DontShowOnScreen, True)
        self.resize(1, 1)
        self.registered = False
        if sys.platform != "win32":
            return
        try:
            handle = int(self.winId())
            self.registered = bool(
                ctypes.windll.user32.RegisterHotKey(handle, _HOTKEY_ID, modifiers, virtual_key)
            )
        except Exception:  # pragma: no cover - platform specific
            log.debug("RegisterHotKey failed", exc_info=True)
            self.registered = False

    def nativeEvent(self, event_type, message):  # noqa: N802
        if sys.platform == "win32" and event_type == b"windows_generic_MSG":
            try:
                from ctypes import wintypes

                class _MSG(ctypes.Structure):
                    _fields_ = [
                        ("hWnd", wintypes.HWND),
                        ("message", wintypes.UINT),
                        ("wParam", ctypes.c_size_t),
                        ("lParam", ctypes.c_ssize_t),
                        ("time", wintypes.DWORD),
                        ("pt_x", wintypes.LONG),
                        ("pt_y", wintypes.LONG),
                    ]

                msg = _MSG.from_address(int(message))
                if msg.message == 0x0312:  # WM_HOTKEY
                    self.pressed.emit()
                    return True, 0
            except Exception:  # pragma: no cover - never break message dispatch
                pass
        return super().nativeEvent(event_type, message)

    def closeEvent(self, event):  # noqa: N802
        if sys.platform == "win32" and self.registered:
            try:
                ctypes.windll.user32.UnregisterHotKey(int(self.winId()), _HOTKEY_ID)
            except Exception:  # pragma: no cover - platform specific
                pass
        super().closeEvent(event)


class FindMouseTool(ScrollPage):
    title = "Find My Mouse"
    subtitle = "Dim the desktop and spotlight where the pointer is"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._overlay: CursorSpotlight | None = None
        self._hotkey: _HotkeyWindow | None = None

        card = SectionCard("Spotlight", "Trigger it whenever you lose the pointer")
        card.body.addWidget(field_label("STYLE"))
        self.style_box = QComboBox()
        self.style_box.addItems(list(CursorSpotlight.MODES))
        card.body.addWidget(self.style_box)

        card.body.addWidget(field_label("DURATION"))
        self.duration = QSlider(Qt.Horizontal)
        self.duration.setRange(1, 8)
        self.duration.setValue(2)
        card.body.addWidget(self.duration)
        self.duration_label = hint("2 seconds")
        card.body.addWidget(self.duration_label)
        self.duration.valueChanged.connect(
            lambda value: self.duration_label.setText(f"{value} second{'s' if value != 1 else ''}")
        )

        card.body.addWidget(field_label("DIMMING"))
        self.dimming = QSlider(Qt.Horizontal)
        self.dimming.setRange(20, 100)
        self.dimming.setValue(80)
        card.body.addWidget(self.dimming)
        self.dimming_label = hint("80%")
        card.body.addWidget(self.dimming_label)
        self.dimming.valueChanged.connect(
            lambda value: self.dimming_label.setText(f"{value}%")
        )

        actions = QHBoxLayout()
        actions.setSpacing(8)
        show_button = make_button("Highlight cursor", "primary", "tester")
        show_button.clicked.connect(self.show_spotlight)
        actions.addWidget(show_button)
        actions.addStretch(1)
        card.body.addLayout(actions)

        self.hotkey_hint = hint("")
        card.body.addWidget(self.hotkey_hint)
        card.body.addWidget(hint("Click anywhere or press any key to dismiss the overlay."))
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

        self._install_hotkey()

    def _install_hotkey(self) -> None:
        if sys.platform != "win32":
            self.hotkey_hint.setText("Global hotkeys are only available on Windows.")
            return
        hotkey = _HotkeyWindow(_HOTKEY_MODS, _HOTKEY_VK)
        hotkey.pressed.connect(self.show_spotlight)
        self._hotkey = hotkey
        if hotkey.registered:
            self.hotkey_hint.setText("Press Ctrl+Alt+M anywhere to spotlight the cursor.")
        else:
            self.hotkey_hint.setText(
                "Ctrl+Alt+M is already used by another application, so use the button."
            )

    def show_spotlight(self) -> None:
        if self._overlay is not None:
            self._overlay.close()
        overlay = CursorSpotlight(
            self.style_box.currentText(),
            float(self.duration.value()),
            self.dimming.value() / 100.0,
        )
        self._overlay = overlay
        overlay.start()

    def refresh(self) -> None:
        pass

"""Left navigation rail: brand, page links and live engine status.

The window now uses the normal Windows frame, so this rail starts below the
title bar and holds nothing but navigation.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from app.constants import APP_VERSION
from app.ui.components.chips import Pill
from app.ui.icons import icon_pixmap
from app.ui.theme import color, palette

NAV_GROUPS = (
    ("Workspace", (("dashboard", "Dashboard", "dashboard"), ("mapper", "Key Mapper", "keyboard"), ("tester", "Key Tester", "tester"), ("voice", "Voice FX", "wave"))),
    ("Library", (("profiles", "Profiles", "profiles"), ("activity", "Activity", "activity"), ("tools", "Tools", "tools"))),
)

SETTINGS_ITEM = ("settings", "Settings", "settings")


class LogoMark(QWidget):
    def __init__(self, size: int = 30, parent: QWidget | None = None):
        super().__init__(parent)
        self._size = size
        self.setFixedSize(size, size)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(0, 0, self._size, self._size)
        painter.setBrush(color(p["accent"]["primary"]))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(rect, self._size * 0.3, self._size * 0.3)
        font = QFont(self.font())
        font.setPointSizeF(self._size * 0.46)
        font.setWeight(QFont.Bold)
        painter.setFont(font)
        painter.setPen(color("#FFFFFF"))
        painter.drawText(rect, Qt.AlignCenter, "A")
        painter.end()


class NavButton(QWidget):
    clicked = Signal(str)

    def __init__(self, key: str, label: str, icon_name: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.key = key
        self.label = label
        self.icon_name = icon_name
        self.active = False
        self._hover = False
        self.setFixedHeight(36)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setToolTip(label)

    def set_active(self, active: bool) -> None:
        if self.active == active:
            return
        self.active = active
        self.update()

    def enterEvent(self, event):  # noqa: N802
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):  # noqa: N802
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event):  # noqa: N802
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit(self.key)
        super().mouseReleaseEvent(event)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(196, 36)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(2, 2, -2, -2)

        if self.active:
            painter.setBrush(color(p["accent"]["primary"], 36 if p["is_dark"] else 28))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 9, 9)
            painter.setBrush(color(p["accent"]["primary"], 235))
            painter.drawRoundedRect(QRectF(rect.left() - 1, rect.center().y() - 8, 3, 16), 1.5, 1.5)
        elif self._hover:
            painter.setBrush(color(p["white"], 20))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 9, 9)

        if self.active:
            tint = p["accent"]["secondary"] if p["is_dark"] else p["accent"]["primary"]
        else:
            tint = p["text"] if self._hover else p["muted"]
        painter.drawPixmap(int(rect.left() + 11), int(rect.center().y() - 8), icon_pixmap(self.icon_name, tint, 16, 1.7))

        font = QFont(self.font())
        font.setPointSizeF(10.6)
        font.setWeight(QFont.DemiBold if self.active else QFont.Medium)
        painter.setFont(font)
        painter.setPen(color(p["text"] if (self.active or self._hover) else p["muted"]))
        painter.drawText(
            QRectF(rect.left() + 38, rect.top(), rect.width() - 46, rect.height()),
            Qt.AlignVCenter | Qt.AlignLeft,
            self.label,
        )
        painter.end()


class Sidebar(QFrame):
    navigated = Signal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(236)
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.nav_buttons: dict[str, NavButton] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 14, 16)
        layout.setSpacing(3)

        brand = QHBoxLayout()
        brand.setSpacing(10)
        brand.setContentsMargins(6, 0, 0, 0)
        brand.addWidget(LogoMark(30))
        name_box = QVBoxLayout()
        name_box.setContentsMargins(0, 0, 0, 0)
        name_box.setSpacing(0)
        name = QLabel("Amue KeyFlow")
        name.setObjectName("BrandName")
        tagline = QLabel("KEYBOARD & VOICE")
        tagline.setProperty("muted", True)
        tagline_font = tagline.font()
        tagline_font.setPointSizeF(8.4)
        tagline_font.setWeight(QFont.DemiBold)
        tagline.setFont(tagline_font)
        name_box.addWidget(name)
        name_box.addWidget(tagline)
        brand.addLayout(name_box)
        brand.addStretch(1)
        layout.addLayout(brand)
        layout.addSpacing(22)

        for group_label, items in NAV_GROUPS:
            caption = QLabel(group_label.upper())
            caption.setProperty("muted", True)
            caption_font = caption.font()
            caption_font.setPointSizeF(8.8)
            caption_font.setWeight(QFont.Bold)
            caption.setFont(caption_font)
            caption.setContentsMargins(8, 0, 0, 0)
            layout.addWidget(caption)
            layout.addSpacing(6)
            for key, text, icon_name in items:
                self._add_nav(layout, key, text, icon_name)
            layout.addSpacing(16)

        layout.addStretch(1)

        self.override_host = QWidget()
        override_layout = QHBoxLayout(self.override_host)
        override_layout.setContentsMargins(4, 0, 4, 6)
        override_layout.setSpacing(6)
        self.override_pill = Pill("", "info", compact=True, dot=False)
        self.override_pill.setToolTip("An app override is layered on top of the active profile")
        override_layout.addWidget(self.override_pill)
        override_layout.addStretch(1)
        self.override_host.setVisible(False)
        layout.addWidget(self.override_host)

        self.status_card = _StatusCard()
        layout.addWidget(self.status_card)
        layout.addSpacing(8)

        self._add_nav(layout, *SETTINGS_ITEM)

        version = QLabel(f"Version {APP_VERSION}")
        version.setProperty("muted", True)
        font = version.font()
        font.setPointSizeF(9.2)
        version.setFont(font)
        version.setContentsMargins(10, 8, 0, 0)
        layout.addWidget(version)

    def _add_nav(self, layout: QVBoxLayout, key: str, text: str, icon_name: str) -> None:
        button = NavButton(key, text, icon_name)
        button.clicked.connect(self.navigated.emit)
        self.nav_buttons[key] = button
        layout.addWidget(button)

    def set_active(self, key: str) -> None:
        for nav_key, button in self.nav_buttons.items():
            button.set_active(nav_key == key)

    def set_status(self, running: bool, enabled: bool, paused: bool, emergency: bool) -> None:
        self.status_card.set_state(running, enabled, paused, emergency)

    def set_override(self, override) -> None:
        """Show the app override that is currently layered on the profile."""
        if override is None:
            self.override_host.setVisible(False)
            return
        count = getattr(override, "mapping_count", 0)
        label = override.executable if not count else f"{override.executable} \u00b7 {count}"
        self.override_pill.set_text(label)
        self.override_host.setVisible(True)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect())
        painter.fillRect(rect, QColor(p["sidebar"]))
        painter.setPen(QPen(color(p["white"], p["border_alpha"]), 1))
        painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right()), int(rect.bottom()))
        painter.end()


class _StatusCard(QFrame):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("StatusCard")
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.setFixedHeight(58)
        self._running = False
        self._enabled = True
        self._paused = False
        self._emergency = False

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 10, 8)
        layout.setSpacing(9)
        self._dot = _StatusDot()
        layout.addWidget(self._dot, 0, Qt.AlignTop)
        box = QVBoxLayout()
        box.setSpacing(0)
        box.setContentsMargins(0, 1, 0, 0)
        self._title = QLabel("Engine stopped")
        self._title.setObjectName("StatusTitle")
        self._subtitle = QLabel("Keys pass through")
        self._subtitle.setObjectName("StatusSub")
        box.addWidget(self._title)
        box.addWidget(self._subtitle)
        layout.addLayout(box)
        layout.addStretch(1)

    def set_state(self, running: bool, enabled: bool, paused: bool, emergency: bool) -> None:
        state = (running, enabled, paused, emergency)
        if state == (self._running, self._enabled, self._paused, self._emergency):
            return
        self._running, self._enabled, self._paused, self._emergency = state
        if emergency:
            self._title.setText("Emergency stop")
            self._subtitle.setText("Keyboard restored")
        elif not running:
            self._title.setText("Engine stopped")
            self._subtitle.setText("Keys pass through")
        elif paused:
            self._title.setText("Paused")
            self._subtitle.setText("Keys pass through")
        elif enabled:
            self._title.setText("Mappings on")
            self._subtitle.setText("Everything is live")
        else:
            self._title.setText("Mappings off")
            self._subtitle.setText("Keys pass through")
        self._dot.set_state(self._dot_color())
        self.update()

    def _dot_color(self) -> str:
        p = palette()
        if self._emergency:
            return p["danger"]
        if not self._running:
            return p["faint"]
        if self._paused or not self._enabled:
            return p["warning"]
        return p["success"]

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(2, 1, -2, -1)
        painter.setBrush(color(p["white"], 16 if p["is_dark"] else 26))
        painter.setPen(QPen(color(p["white"], p["border_alpha"]), 1))
        painter.drawRoundedRect(rect, 10, 10)
        painter.end()


class _StatusDot(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedSize(9, 9)
        self._color = palette()["success"]
        self.setContentsMargins(0, 4, 0, 0)

    def set_state(self, tint: str) -> None:
        self._color = tint
        self.update()

    def paintEvent(self, event):  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setBrush(color(self._color, 70))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(0, 0, 9, 9))
        painter.setBrush(color(self._color, 245))
        painter.drawEllipse(QRectF(2.5, 2.5, 4, 4))
        painter.end()

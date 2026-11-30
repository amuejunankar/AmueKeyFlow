"""Left navigation rail: brand, quick jump, grouped pages and live engine status.

The rail can collapse to an icon-only strip (persisted by the window), which
keeps the workspace wide on small screens while every destination stays one
click away.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.constants import APP_VERSION
from app.ui.components.chips import Pill
from app.ui.icons import icon_pixmap
from app.ui.theme import color, palette

EXPANDED_WIDTH = 248
COLLAPSED_WIDTH = 84

NAV_GROUPS = (
    (
        "Work",
        (
            ("dashboard", "Dashboard", "dashboard"),
            ("mapper", "Key Mapper", "keyboard"),
            ("profiles", "Profiles", "profiles"),
        ),
    ),
    (
        "Live",
        (
            ("tester", "Key Tester", "tester"),
            ("voice", "Voice FX", "wave"),
            ("activity", "Activity", "activity"),
        ),
    ),
    (("More", (("tools", "Tools", "tools"),))),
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

    def __init__(
        self,
        key: str,
        label: str,
        icon_name: str,
        shortcut: str = "",
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.key = key
        self.label = label
        self.icon_name = icon_name
        self.shortcut = shortcut
        self.active = False
        self._hover = False
        self.compact = False
        self.setFixedHeight(38)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setToolTip(f"{label}  ·  {shortcut}" if shortcut else label)
        self.setAccessibleName(label)

    def set_active(self, active: bool) -> None:
        if self.active == active:
            return
        self.active = active
        self.update()

    def set_compact(self, compact: bool) -> None:
        if self.compact == compact:
            return
        self.compact = compact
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
        return QSize(EXPANDED_WIDTH - 30, 38)

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(2, 2, -2, -2)

        if self.active:
            painter.setBrush(color(p["accent"]["primary"], 40 if p["is_dark"] else 30))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 10, 10)
        elif self._hover:
            painter.setBrush(color(p["white"], 20))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 10, 10)

        if self.active:
            tint = p["accent"]["secondary"] if p["is_dark"] else p["accent"]["primary"]
        else:
            tint = p["text"] if self._hover else p["muted"]

        if self.compact:
            painter.drawPixmap(
                int(rect.center().x() - 9),
                int(rect.center().y() - 9),
                icon_pixmap(self.icon_name, tint, 18, 1.7),
            )
            painter.end()
            return

        painter.drawPixmap(
            int(rect.left() + 12),
            int(rect.center().y() - 8),
            icon_pixmap(self.icon_name, tint, 17, 1.7),
        )
        font = QFont(self.font())
        font.setPointSizeF(10.7)
        font.setWeight(QFont.DemiBold if self.active else QFont.Medium)
        painter.setFont(font)
        painter.setPen(color(p["text"] if (self.active or self._hover) else p["muted"]))
        painter.drawText(
            QRectF(rect.left() + 40, rect.top(), rect.width() - 76, rect.height()),
            Qt.AlignVCenter | Qt.AlignLeft,
            self.label,
        )
        if self.shortcut:
            hint_font = QFont(self.font())
            hint_font.setPointSizeF(8.6)
            hint_font.setWeight(QFont.Medium)
            painter.setFont(hint_font)
            painter.setPen(color(p["faint"] if not self.active else p["muted"]))
            painter.drawText(
                QRectF(rect.right() - 40, rect.top(), 34, rect.height()),
                Qt.AlignVCenter | Qt.AlignRight,
                self.shortcut,
            )
        painter.end()


class _CollapseButton(QPushButton):
    """Small chevron that folds the rail to icons only."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._collapsed = False
        self._hover = False
        self.setFixedSize(26, 26)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("QPushButton { background: transparent; border: none; padding: 0px; }")
        self.setToolTip("Collapse the sidebar")

    def set_collapsed(self, collapsed: bool) -> None:
        self._collapsed = collapsed
        self.setToolTip("Expand the sidebar" if collapsed else "Collapse the sidebar")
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
            painter.setBrush(color(p["white"], 24))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 7, 7)
        pixmap = icon_pixmap("chevron-down", p["muted"], 14, 1.8)
        painter.translate(self.width() / 2, self.height() / 2)
        painter.rotate(-90 if self._collapsed else 90)
        painter.drawPixmap(-7, -7, pixmap)
        painter.end()


class Sidebar(QFrame):
    navigated = Signal(str)
    collapse_toggled = Signal(bool)
    search_requested = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(EXPANDED_WIDTH)
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.nav_buttons: dict[str, NavButton] = {}
        self.compact = False
        self._group_labels: list[QLabel] = []

        self.layout_root = QVBoxLayout(self)
        self.layout_root.setContentsMargins(14, 16, 12, 14)
        self.layout_root.setSpacing(3)

        self.brand_row = QHBoxLayout()
        self.brand_row.setSpacing(10)
        self.brand_row.setContentsMargins(4, 0, 0, 0)
        self.logo = LogoMark(30)
        self.brand_row.addWidget(self.logo)
        self.name_box = QVBoxLayout()
        self.name_box.setContentsMargins(0, 0, 0, 0)
        self.name_box.setSpacing(0)
        self.name_label = QLabel("Amue KeyFlow")
        self.name_label.setObjectName("BrandName")
        self.tagline_label = QLabel("KEYBOARD & VOICE")
        self.tagline_label.setProperty("muted", True)
        tagline_font = self.tagline_label.font()
        tagline_font.setPointSizeF(8.4)
        tagline_font.setWeight(QFont.DemiBold)
        self.tagline_label.setFont(tagline_font)
        self.name_box.addWidget(self.name_label)
        self.name_box.addWidget(self.tagline_label)
        self.brand_row.addLayout(self.name_box)
        self.brand_row.addStretch(1)
        self.collapse_button = _CollapseButton()
        self.collapse_button.clicked.connect(self._toggle_collapsed)
        self.brand_row.addWidget(self.collapse_button, 0, Qt.AlignTop)
        self.layout_root.addLayout(self.brand_row)
        self.layout_root.addSpacing(16)

        self.jump_button = QPushButton("Quick jump   Ctrl K")
        self.jump_button.setObjectName("QuickJump")
        self.jump_button.setCursor(Qt.PointingHandCursor)
        self.jump_button.setToolTip("Jump to a page, tool, mapping or action (Ctrl+K)")
        self.jump_button.setAccessibleName("Quick jump")
        self.jump_button.clicked.connect(self.search_requested.emit)
        self.layout_root.addWidget(self.jump_button)
        self.layout_root.addSpacing(14)

        self.groups_box = QVBoxLayout()
        self.groups_box.setContentsMargins(0, 0, 0, 0)
        self.groups_box.setSpacing(2)
        self.layout_root.addLayout(self.groups_box)

        shortcut_index = 1
        for group_label, items in NAV_GROUPS:
            caption = QLabel(group_label.upper())
            caption.setProperty("muted", True)
            caption_font = caption.font()
            caption_font.setPointSizeF(8.6)
            caption_font.setWeight(QFont.Bold)
            caption.setFont(caption_font)
            caption.setContentsMargins(10, 0, 0, 0)
            self.groups_box.addWidget(caption)
            self._group_labels.append(caption)
            self.groups_box.addSpacing(4)
            for key, text, icon_name in items:
                self._add_nav(self.groups_box, key, text, icon_name, f"Alt+{shortcut_index}")
                shortcut_index += 1
            self.groups_box.addSpacing(14)

        self.layout_root.addStretch(1)

        self.override_host = QWidget()
        override_layout = QHBoxLayout(self.override_host)
        override_layout.setContentsMargins(4, 0, 4, 6)
        override_layout.setSpacing(6)
        self.override_pill = Pill("", "info", compact=True, dot=False)
        self.override_pill.setToolTip("An app override is layered on top of the active profile")
        override_layout.addWidget(self.override_pill)
        override_layout.addStretch(1)
        self.override_host.setVisible(False)
        self.layout_root.addWidget(self.override_host)

        self.status_card = _StatusCard()
        self.layout_root.addWidget(self.status_card)
        self.layout_root.addSpacing(8)

        self._add_nav(self.layout_root, *SETTINGS_ITEM, "Alt+8")

        self.version_label = QLabel(f"Version {APP_VERSION}")
        self.version_label.setProperty("muted", True)
        version_font = self.version_label.font()
        version_font.setPointSizeF(9.2)
        self.version_label.setFont(version_font)
        self.version_label.setContentsMargins(10, 8, 0, 0)
        self.layout_root.addWidget(self.version_label)

    # -- navigation --------------------------------------------------------
    def _add_nav(self, layout: QVBoxLayout, key: str, text: str, icon_name: str, shortcut: str = "") -> None:
        button = NavButton(key, text, icon_name, shortcut)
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
        self.override_host.setVisible(not self.compact)
        self.override_pill.setToolTip(label)

    # -- collapse ----------------------------------------------------------
    def _toggle_collapsed(self) -> None:
        self.set_collapsed(not self.compact, emit=True)

    def set_collapsed(self, collapsed: bool, emit: bool = False) -> None:
        collapsed = bool(collapsed)
        if self.compact == collapsed:
            self._sync_collapse_controls()
            return
        self.compact = collapsed
        self.setFixedWidth(COLLAPSED_WIDTH if collapsed else EXPANDED_WIDTH)
        self.name_label.setVisible(not collapsed)
        self.tagline_label.setVisible(not collapsed)
        for label in self._group_labels:
            label.setVisible(not collapsed)
        for button in self.nav_buttons.values():
            button.set_compact(collapsed)
        self.jump_button.setVisible(not collapsed)
        self.status_card.set_compact(collapsed)
        self.version_label.setVisible(not collapsed)
        self.override_host.setVisible(not collapsed and self.override_host.isVisible())
        self.collapse_button.set_collapsed(collapsed)
        self._sync_collapse_controls()
        if emit:
            self.collapse_toggled.emit(collapsed)

    def _sync_collapse_controls(self) -> None:
        self.name_label.setVisible(not self.compact)
        self.tagline_label.setVisible(not self.compact)
        # In compact mode the logo and the collapse button share the strip.
        if self.compact:
            self.brand_row.setContentsMargins(8, 0, 2, 0)
        else:
            self.brand_row.setContentsMargins(4, 0, 0, 0)
        self.jump_button.setVisible(not self.compact)

    def refresh_theme(self) -> None:
        """Repaint cached colours after the palette changed."""
        self.status_card.refresh_palette()
        self.update()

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
        self.setFixedHeight(62)
        self._running = False
        self._enabled = True
        self._paused = False
        self._emergency = False
        self.compact = False

        self.layout_card = QHBoxLayout(self)
        self.layout_card.setContentsMargins(12, 9, 10, 9)
        self.layout_card.setSpacing(9)
        self._dot = _StatusDot()
        self.layout_card.addWidget(self._dot, 0, Qt.AlignTop)
        self.box = QVBoxLayout()
        self.box.setSpacing(0)
        self.box.setContentsMargins(0, 1, 0, 0)
        self._title = QLabel("Engine stopped")
        self._title.setObjectName("StatusTitle")
        self._subtitle = QLabel("Keys pass through")
        self._subtitle.setObjectName("StatusSub")
        self.box.addWidget(self._title)
        self.box.addWidget(self._subtitle)
        self.layout_card.addLayout(self.box)
        self.layout_card.addStretch(1)

    def set_compact(self, compact: bool) -> None:
        self.compact = compact
        self._title.setVisible(not compact)
        self._subtitle.setVisible(not compact)
        self.setFixedHeight(38 if compact else 62)
        self.layout_card.setContentsMargins(0 if compact else 12, 4 if compact else 8, 0 if compact else 10, 4 if compact else 8)
        if compact:
            self.layout_card.setAlignment(self._dot, Qt.AlignCenter)
        else:
            self.layout_card.setAlignment(self._dot, Qt.AlignTop)
        self.setToolTip(f"{self._title.text()} · {self._subtitle.text()}" if compact else "")
        self.update()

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
        if self.compact:
            self.setToolTip(f"{self._title.text()} · {self._subtitle.text()}")
        self.update()

    def refresh_palette(self) -> None:
        """Recalculate the dot for the current palette (theme switches)."""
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

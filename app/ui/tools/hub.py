"""The Tools page: a rail of utilities with one content pane."""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

log = logging.getLogger(__name__)

TOOLS = (
    ("timer", "Floating Timer"),
    ("soundboard", "Soundboard"),
    ("findmouse", "Find My Mouse"),
    ("performance", "Performance"),
    ("power", "Power Plans"),
    ("dns", "DNS Switcher"),
    ("wifi", "Wi-Fi"),
    ("bandwidth", "Bandwidth Limiter"),
    ("empty", "Empty Folders"),
    ("duplicates", "Duplicate Files"),
    ("screenshot", "Quick Screenshot"),
    ("controller", "Controller Tester"),
    ("latency", "Keyboard Latency"),
    ("deadpixel", "Dead Pixel Test"),
    ("numpad", "Virtual Numpad"),
    ("macropad", "Macro Keyboard"),
)


class ToolsPage(QWidget):
    title = "Tools"
    subtitle = "Utilities for your desktop, network and disk"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(parent)
        self.controller = controller
        self.setObjectName("Page")
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.current_key = ""

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 10, 24, 24)
        layout.setSpacing(24)

        rail = QVBoxLayout()
        rail.setSpacing(8)
        heading = QLabel("TOOLS")
        heading.setObjectName("SectionTitle")
        heading.setContentsMargins(4, 0, 0, 0)
        rail.addWidget(heading)

        self.list = QListWidget()
        self.list.setObjectName("ToolRail")
        self.list.setFixedWidth(206)
        self.list.setFrameShape(QListWidget.NoFrame)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        rail.addWidget(self.list, 1)
        layout.addLayout(rail)

        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)

        from app.ui.tools.bandwidth_tool import BandwidthTool
        from app.ui.tools.controller_tool import ControllerTool
        from app.ui.tools.dead_pixel_tool import DeadPixelTool
        from app.ui.tools.disk_tool import EmptyFoldersTool
        from app.ui.tools.dns_tool import DnsTool
        from app.ui.tools.duplicates_tool import DuplicatesTool
        from app.ui.tools.find_mouse import FindMouseTool
        from app.ui.tools.latency_tool import LatencyTool
        from app.ui.tools.macro_pad_tool import MacroPadTool
        from app.ui.tools.numpad_tool import NumpadTool
        from app.ui.tools.performance_tool import PerformanceTool
        from app.ui.tools.power_tool import PowerTool
        from app.ui.tools.screenshot_tool import ScreenshotTool
        from app.ui.tools.soundboard_tool import SoundboardTool
        from app.ui.tools.timer_tool import TimerTool
        from app.ui.tools.wifi_tool import WifiTool

        factories = {
            "timer": TimerTool,
            "soundboard": SoundboardTool,
            "findmouse": FindMouseTool,
            "performance": PerformanceTool,
            "power": PowerTool,
            "dns": DnsTool,
            "wifi": WifiTool,
            "bandwidth": BandwidthTool,
            "empty": EmptyFoldersTool,
            "duplicates": DuplicatesTool,
            "screenshot": ScreenshotTool,
            "controller": ControllerTool,
            "latency": LatencyTool,
            "deadpixel": DeadPixelTool,
            "numpad": NumpadTool,
            "macropad": MacroPadTool,
        }

        # Each utility is built when its row is picked, so opening Tools does
        # not create ten widget trees (and their polling timers) at once.
        self._factories = factories
        self.pages: dict[str, QWidget] = {}
        for key, label in TOOLS:
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, key)
            self.list.addItem(item)

        self.list.currentRowChanged.connect(self._on_row_changed)
        self.list.setCurrentRow(0)

    def _tool(self, key: str) -> QWidget | None:
        page = self.pages.get(key)
        if page is None:
            factory = self._factories.get(key)
            if factory is None:
                return None
            page = factory(self.controller)
            self.pages[key] = page
            self.stack.addWidget(page)
        return page

    def _on_row_changed(self, row_index: int) -> None:
        if row_index < 0:
            return
        item = self.list.item(row_index)
        key = item.data(Qt.UserRole)
        page = self._tool(key)
        if page is None:
            return
        self.stack.setCurrentWidget(page)
        self.current_key = key
        try:
            page.on_shown()
        except Exception:  # pragma: no cover - a page must not break the hub
            log.exception("Showing the %s tool failed", key)

    def select_tool(self, key: str) -> bool:
        """Select a utility by key (used by the quick-jump palette)."""
        for row in range(self.list.count()):
            item = self.list.item(row)
            if item.data(Qt.UserRole) == key:
                self.list.setCurrentRow(row)
                return True
        return False

    # -- honoured by MainWindow -------------------------------------------
    def refresh(self) -> None:
        page = self.pages.get(self.current_key)
        if page is not None:
            try:
                page.refresh()
            except Exception:  # pragma: no cover
                log.exception("Refreshing the %s tool failed", self.current_key)

    def on_shown(self) -> None:
        self.refresh()

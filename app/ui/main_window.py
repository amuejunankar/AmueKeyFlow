"""Application shell: native window frame, sidebar, top bar and page stack."""

from __future__ import annotations

import ctypes
import logging
import sys

from PySide6.QtCore import QEvent, QSettings, QTimer, Qt
from PySide6.QtGui import QColor, QKeySequence, QPainter, QShortcut
from PySide6.QtWidgets import QApplication, QHBoxLayout, QStackedWidget, QVBoxLayout, QWidget

from app.constants import APP_NAME
from app.ui.activity import ActivityPage
from app.ui.dashboard import DashboardPage
from app.ui.components.dialogs import ShortcutsDialog
from app.ui.icons import app_icon
from app.ui.key_mapper import KeyMapperPage
from app.ui.key_tester import KeyTesterPage
from app.ui.profiles import ProfilesPage
from app.ui.settings import SettingsPage
from app.ui.sidebar import Sidebar
from app.ui.theme import palette
from app.ui.tools import ToolsPage
from app.ui.topbar import TopBar
from app.ui.voice_fx import VoiceFxPage

log = logging.getLogger(__name__)

#: DwmSetWindowAttribute ids for the native caption bar (Windows 10/11).
_DWMWA_USE_IMMERSIVE_DARK_MODE = 20
_DWMWA_CAPTION_COLOR = 35
_DWMWA_TEXT_COLOR = 36


class MainWindow(QWidget):
    def __init__(self, controller):
        super().__init__(None)
        self.controller = controller
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(app_icon(128))
        self.setMinimumSize(960, 640)
        self.resize(1240, 820)
        self._allow_close = False
        self._tray_hint_shown = False
        self._settings = QSettings("Amue", "AmueKeyFlow")

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.navigated.connect(self.navigate)
        self.sidebar.search_requested.connect(self.controller.open_search)
        self.sidebar.collapse_toggled.connect(self._on_sidebar_collapsed)
        root.addWidget(self.sidebar)

        content = QWidget()
        content.setAttribute(Qt.WA_StyledBackground, False)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.topbar = TopBar()
        self.topbar.search_requested.connect(self.controller.open_search)
        self.topbar.mappings_toggled.connect(self.controller.set_mappings_enabled)
        self.topbar.pause_clicked.connect(self.controller.toggle_pause)
        content_layout.addWidget(self.topbar)

        self.stack = QStackedWidget()
        # Pages are built the first time they are opened.  Constructing all
        # eight up front cost startup time and kept a large widget tree (and
        # its timers) resident for pages nobody had visited yet.
        self._page_factories = {
            "dashboard": DashboardPage,
            "mapper": KeyMapperPage,
            "tester": KeyTesterPage,
            "voice": VoiceFxPage,
            "profiles": ProfilesPage,
            "activity": ActivityPage,
            "tools": ToolsPage,
            "settings": SettingsPage,
        }
        self.pages: dict[str, QWidget] = {}
        content_layout.addWidget(self.stack, 1)
        root.addWidget(content, 1)

        self.current_page_key = "dashboard"
        self.navigate("dashboard")

        QShortcut(QKeySequence("Ctrl+K"), self, activated=self.controller.open_search)
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.controller.create_mapping)
        QShortcut(QKeySequence("Ctrl+Shift+P"), self, activated=self.controller.toggle_pause)
        QShortcut(QKeySequence("?"), self, activated=self.show_shortcuts)
        for index, page_key in enumerate(self._page_factories, start=1):
            QShortcut(
                QKeySequence(f"Alt+{index}"),
                self,
                activated=lambda key=page_key: self.navigate(key),
            )

        self._restore_geometry()
        self.sidebar.set_collapsed(
            # QSettings stores booleans as the strings "true"/"false", and
            # bool("false") is True, so the type has to be requested.
            bool(self._settings.value("window/sidebar_collapsed", False, type=bool)),
        )

    def show_shortcuts(self) -> None:
        """Open the cheat sheet, except while the user is typing in a field."""
        focus = QApplication.focusWidget()
        if focus is not None and any(
            focus.inherits(widget) for widget in ("QLineEdit", "QPlainTextEdit", "QTextEdit", "QAbstractSpinBox")
        ):
            return
        dialog = ShortcutsDialog(self)
        dialog.center_on_parent()
        dialog.exec()

    # -- navigation --------------------------------------------------------
    def _page(self, key: str) -> QWidget:
        """Return a page, building it on first visit."""
        page = self.pages.get(key)
        if page is None:
            page = self._page_factories[key](self.controller)
            self.pages[key] = page
            self.stack.addWidget(page)
        return page

    def navigate(self, key: str) -> None:
        if key not in self._page_factories:
            return
        page = self._page(key)
        self.stack.setCurrentWidget(page)
        self.current_page_key = key
        self.sidebar.set_active(key)
        self.topbar.set_page(getattr(page, "title", ""), getattr(page, "subtitle", ""))
        try:
            page.on_shown()
        except Exception:  # pragma: no cover
            log.exception("Page refresh failed for %s", key)

    def open_tool(self, key: str) -> None:
        """Open the Tools page with one utility already selected."""
        self.navigate("tools")
        page = self.pages.get("tools")
        select = getattr(page, "select_tool", None)
        if callable(select):
            select(key)

    def _on_sidebar_collapsed(self, collapsed: bool) -> None:
        try:
            self._settings.setValue("window/sidebar_collapsed", bool(collapsed))
        except Exception:  # pragma: no cover - cosmetics must not fail
            pass

    def refresh_theme(self) -> None:
        """Repaint widgets that cache palette colours instead of reading them."""
        self.sidebar.refresh_theme()
        self.topbar.update()
        self.update()
        self._apply_native_frame()

    def refresh_current_page(self) -> None:
        page = self.pages.get(self.current_page_key)
        if page is not None:
            try:
                page.refresh()
            except Exception:  # pragma: no cover
                log.exception("Refreshing %s failed", self.current_page_key)
        status = self.controller.engine.status()
        self.sidebar.set_status(status["running"], status["enabled"], status["paused"], status["emergency"])
        self.topbar.set_mappings_enabled(status["enabled"])
        self.topbar.set_paused(status["paused"])
        self._sync_title(status)

    def _sync_title(self, status: dict) -> None:
        """Answer "is it on?" from the taskbar and Alt-Tab."""
        parts = [APP_NAME, f"— {self.controller.profiles.active.name}"]
        if status["emergency"]:
            parts.append("· Emergency stop")
        elif not status["enabled"]:
            parts.append("· Mappings off")
        elif not status["running"]:
            parts.append("· Engine off")
        elif status["paused"]:
            parts.append("· Paused")
        self.setWindowTitle(" ".join(parts))

    def refresh_all_pages(self) -> None:
        """Refresh the visible page; hidden pages refresh when next shown.

        Every page already refreshes in ``on_shown``, so rebuilding hidden
        widget trees here only wasted time on profile and theme changes.
        """
        self.refresh_current_page()

    # -- window ------------------------------------------------------------
    def toggle_maximized(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def changeEvent(self, event):  # noqa: N802
        super().changeEvent(event)
        if event.type() == QEvent.WindowStateChange:
            if self.isMinimized() and self.controller.settings.get_bool("minimize_to_tray", False):
                # Hiding from a window-state change has to wait until Qt has
                # finished handling it, otherwise Windows keeps the taskbar entry.
                QTimer.singleShot(0, self.hide)
            self._apply_native_frame()

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._apply_native_frame()

    def closeEvent(self, event):  # noqa: N802
        if self._allow_close:
            self._save_geometry()
            event.accept()
            return
        event.ignore()
        self.controller.request_close()

    def force_close(self) -> None:
        self._allow_close = True
        self.close()

    # -- geometry ----------------------------------------------------------
    def _restore_geometry(self) -> None:
        try:
            saved = self._settings.value("window/geometry")
            if saved is not None and self.restoreGeometry(saved):
                return
            self.resize(1240, 820)
        except Exception:  # pragma: no cover - never block startup on cosmetics
            self.resize(1240, 820)

    def _save_geometry(self) -> None:
        try:
            self._settings.setValue("window/geometry", self.saveGeometry())
            self._settings.setValue("window/maximized", self.isMaximized())
        except Exception:  # pragma: no cover
            pass

    def _apply_native_frame(self) -> None:
        """Colour the native title bar so it matches the active theme."""
        if sys.platform != "win32":
            return
        handle = self.windowHandle()
        if handle is None:
            return
        p = palette()
        try:
            hwnd = int(handle.winId())
            dwm = ctypes.windll.dwmapi
            dark = ctypes.c_int(1 if p["is_dark"] else 0)
            dwm.DwmSetWindowAttribute(hwnd, _DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(dark), ctypes.sizeof(dark))

            def _colorref(hex_color: str) -> int:
                c = QColor(hex_color)
                return c.red() | (c.green() << 8) | (c.blue() << 16)

            caption = ctypes.c_int(_colorref(p["sidebar"]))
            text = ctypes.c_int(_colorref(p["text"]))
            # Only Windows 11 honours these; older builds reject them harmlessly.
            dwm.DwmSetWindowAttribute(hwnd, _DWMWA_CAPTION_COLOR, ctypes.byref(caption), ctypes.sizeof(caption))
            dwm.DwmSetWindowAttribute(hwnd, _DWMWA_TEXT_COLOR, ctypes.byref(text), ctypes.sizeof(text))
        except Exception:  # pragma: no cover - theming must never break the window
            pass

    def paintEvent(self, event):  # noqa: N802
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(palette()["bg"]))
        painter.end()

"""One search box for pages, tools, mappings and global actions."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.ui.components.buttons import make_button
from app.ui.components.dialogs import FramelessSheet
from app.ui.icons import icon_pixmap
from app.ui.theme import palette

#: ``(key, label, icon, hint)`` in sidebar order.
PAGES = (
    ("dashboard", "Dashboard", "dashboard", "Overview"),
    ("mapper", "Key Mapper", "keyboard", "Mappings"),
    ("tester", "Key Tester", "tester", "Check a key"),
    ("voice", "Voice FX", "wave", "Microphone"),
    ("profiles", "Profiles", "info", "Mapping sets"),
    ("activity", "Activity", "activity", "Event log"),
    ("tools", "Tools", "tools", "Sixteen utilities"),
    ("settings", "Settings", "settings", "Preferences"),
)

#: ``(key, label, icon)`` for the Tools hub.
TOOLS = (
    ("timer", "Floating Timer", "activity"),
    ("soundboard", "Soundboard", "wave"),
    ("findmouse", "Find My Mouse", "search"),
    ("performance", "Performance", "dashboard"),
    ("power", "Power Plans", "power"),
    ("dns", "DNS Switcher", "tools"),
    ("wifi", "Wi-Fi", "tools"),
    ("bandwidth", "Bandwidth Limiter", "tools"),
    ("empty", "Empty Folders", "trash"),
    ("duplicates", "Duplicate Files", "copy"),
    ("screenshot", "Quick Screenshot", "copy"),
    ("controller", "Controller Tester", "tester"),
    ("latency", "Keyboard Latency", "activity"),
    ("deadpixel", "Dead Pixel Test", "dashboard"),
    ("numpad", "Virtual Numpad", "keyboard"),
    ("macropad", "Macro Keyboard", "keyboard"),
)

#: ``(key, label, icon, keywords)``; dispatch lives in :meth:`CommandPalette._run_action`.
ACTIONS = (
    ("toggle-mappings", "Toggle mappings on or off", "power", "enable disable engine"),
    ("pause", "Pause or resume mappings", "pause", "hold freeze"),
    ("caffeine", "Toggle keep screen awake", "alert", "caffeine sleep display"),
    ("new-mapping", "Create a new mapping", "plus", "add shortcut"),
    ("export", "Export all profiles", "download", "backup save"),
    ("diagnostics", "Copy diagnostics", "copy", "support crash logs report"),
    ("data-folder", "Open the data folder", "external", "appdata files"),
)


@dataclass
class Entry:
    kind: str
    title: str
    hint: str
    icon: str
    haystack: str
    payload: object = None


class _PaletteInput(QLineEdit):
    """Line edit that hands Up/Down to the result list."""

    stepped = Signal(int)

    def keyPressEvent(self, event):  # noqa: N802
        if event.key() in (Qt.Key_Down, Qt.Key_Up):
            self.stepped.emit(1 if event.key() == Qt.Key_Down else -1)
            event.accept()
            return
        super().keyPressEvent(event)


class CommandPalette(FramelessSheet):
    """A single keystroke away from anything in the app."""

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(
            parent,
            "Quick jump",
            "Pages, tools, mappings and actions",
            width=600,
            height=470,
        )
        self.controller = controller
        self.entries: list[Entry] = []
        self._filtered: list[Entry] = []

        self.input = _PaletteInput()
        self.input.setPlaceholderText("Type a page, tool, mapping or action…")
        self.input.setAccessibleName("Quick jump search")
        self.body.addWidget(self.input)

        self.results = QListWidget()
        self.results.setObjectName("PaletteList")
        self.results.setSpacing(1)
        self.results.itemActivated.connect(self._activate_item)
        self.results.itemClicked.connect(self._activate_item)
        self.body.addWidget(self.results, 1)

        self.empty = QLabel("Nothing matches that. Try “theme”, “soundboard” or “mapping”.")
        self.empty.setProperty("muted", True)
        self.empty.setVisible(False)
        self.body.addWidget(self.empty)

        footer_hint = QLabel("↑ ↓ to move · Enter to open · Esc to close")
        footer_hint.setProperty("muted", True)
        self.footer.addWidget(footer_hint)
        self.footer.addStretch(1)
        close = make_button("Close", "ghost")
        close.clicked.connect(self.reject)
        self.footer.addWidget(close)

        self.input.stepped.connect(self._step)
        self.input.textChanged.connect(self._refresh)
        self.input.returnPressed.connect(self._activate_current)
        self._collect()
        self._refresh("")

    # -- data --------------------------------------------------------------
    def _collect(self) -> None:
        entries: list[Entry] = []
        for key, label, icon, hint in PAGES:
            entries.append(Entry("page", label, f"Page · {hint}", icon, f"{label} page {key}", key))
        for key, label, icon in TOOLS:
            entries.append(Entry("tool", label, "Tool", icon, f"{label} tool {key}", key))
        for key, label, icon, keywords in ACTIONS:
            entries.append(Entry("action", label, "Action", icon, f"{label} action {keywords}", key))
        try:
            overrides = {o.id: o.executable for o in self.controller.db.list_app_overrides()}
            mappings = self.controller.all_mappings()
        except Exception:
            overrides, mappings = {}, []
        for mapping in mappings:
            title = mapping.name or mapping.input_display
            scope = overrides.get(mapping.override_id or "")
            hint = f"{mapping.input_display} → {mapping.output_display}"
            if scope:
                hint = f"{scope} · {hint}"
            entries.append(
                Entry(
                    "mapping",
                    title,
                    hint,
                    "keyboard",
                    " ".join(
                        [
                            title,
                            mapping.input_display,
                            mapping.output_display,
                            mapping.description,
                            scope or "",
                        ]
                    ).lower(),
                    mapping.id,
                )
            )
        self.entries = entries

    def _refresh(self, text: str) -> None:
        words = [word for word in text.strip().lower().split() if word]
        matches = [entry for entry in self.entries if all(word in entry.haystack for word in words)]
        if words:
            prefix = [entry for entry in matches if entry.title.lower().startswith(words[0])]
            rest = [entry for entry in matches if entry not in prefix]
            matches = prefix + rest
        self._filtered = matches[:40]
        self.results.clear()
        for entry in self._filtered:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, entry)
            widget = self._row(entry)
            widget.setFixedHeight(32)
            item.setSizeHint(QSize(0, 32))
            self.results.addItem(item)
            self.results.setItemWidget(item, widget)
        if self._filtered:
            self.results.setCurrentRow(0)
        self.empty.setVisible(not self._filtered)

    def _row(self, entry: Entry) -> QWidget:
        p = palette()
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(8, 5, 10, 5)
        layout.setSpacing(10)
        icon = QLabel()
        icon.setPixmap(icon_pixmap(entry.icon, p["muted"], 16, 1.7))
        icon.setFixedWidth(18)
        layout.addWidget(icon)
        title = QLabel(entry.title)
        layout.addWidget(title)
        layout.addStretch(1)
        hint = QLabel(entry.hint)
        hint.setProperty("muted", True)
        layout.addWidget(hint)
        return widget

    # -- interaction -------------------------------------------------------
    def _step(self, delta: int) -> None:
        if not self._filtered:
            return
        row = self.results.currentRow()
        row = max(0, min(self.results.count() - 1, row + delta))
        self.results.setCurrentRow(row)

    def _activate_current(self) -> None:
        self._activate_item(self.results.currentItem())

    def _activate_item(self, item: QListWidgetItem | None) -> None:
        if item is None:
            return
        entry: Entry = item.data(Qt.UserRole)
        self.accept()
        self._dispatch(entry)

    def _dispatch(self, entry: Entry) -> None:
        controller = self.controller
        if entry.kind == "page":
            controller.navigate(str(entry.payload))
        elif entry.kind == "tool":
            controller.open_tool(str(entry.payload))
        elif entry.kind == "mapping":
            controller.edit_mapping(str(entry.payload))
        elif entry.kind == "action":
            self._run_action(str(entry.payload))

    def _run_action(self, key: str) -> None:
        controller = self.controller
        if key == "toggle-mappings":
            enabled = controller.engine.status()["enabled"]
            controller.set_mappings_enabled(not enabled)
        elif key == "pause":
            controller.toggle_pause()
        elif key == "caffeine":
            controller.set_caffeine(not controller.power.is_enabled())
        elif key == "new-mapping":
            controller.create_mapping()
        elif key == "export":
            controller.export_all()
        elif key == "diagnostics":
            controller.copy_diagnostics()
        elif key == "data-folder":
            controller.open_config_folder()

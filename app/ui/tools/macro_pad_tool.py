"""Floating macro keyboard: custom buttons that type text or fire shortcuts."""

from __future__ import annotations

import json

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.engine.keyboard_simulator import KeyboardSimulator, SendInputError
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import field_label, hint, row
from app.ui.tools.pad_base import FloatingPad

DEFAULT_MACROS: list[dict] = [
    {"label": "Reply", "command": "type:Thanks, I'll get back to you shortly."},
    {"label": "Signature", "command": "type:Best regards,"},
    {"label": "Save all", "command": "ctrl+shift+s"},
    {"label": "Snip", "command": "win+shift+s"},
]


def parse_command(command: str) -> list[tuple[str, str]]:
    """One step per line: ``type:text`` or a chord such as ``ctrl+alt+k``."""
    steps: list[tuple[str, str]] = []
    for line in command.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.lower().startswith("type:"):
            steps.append(("text", line[5:].lstrip()))
        else:
            steps.append(("chord", line.lower()))
    return steps


def run_macro(sim: KeyboardSimulator, command: str) -> None:
    for kind, value in parse_command(command):
        if kind == "text":
            sim.send_text(value)
            continue
        tokens = [token for token in value.split("+") if token]
        if len(tokens) < 2:
            continue
        sim.send_chord(tokens[:-1], tokens[-1])


class MacroEditDialog(QDialog):
    def __init__(self, parent: QWidget | None, label: str = "", command: str = ""):
        super().__init__(parent)
        self.setWindowTitle("Macro key")
        self.setMinimumWidth(400)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        layout.addWidget(field_label("Button label"))
        self.label_edit = QLineEdit(label)
        self.label_edit.setPlaceholderText("Reply")
        layout.addWidget(self.label_edit)

        layout.addWidget(field_label("Action — one step per line"))
        self.command_edit = QPlainTextEdit(command)
        self.command_edit.setPlaceholderText("type:Hello there\nctrl+shift+s")
        self.command_edit.setFixedHeight(120)
        layout.addWidget(self.command_edit)
        layout.addWidget(
            hint("``type:`` types the text literally. Anything else is a chord, like ctrl+alt+k.")
        )

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def value(self) -> dict:
        return {
            "label": self.label_edit.text().strip() or "Macro",
            "command": self.command_edit.toPlainText().strip(),
        }


class MacroPad(FloatingPad):
    def __init__(self, on_run):
        super().__init__("Macro keyboard", "pads/macro")
        self._on_run = on_run
        self._grid = QGridLayout()
        self._grid.setSpacing(6)
        host = QWidget()
        host.setLayout(self._grid)
        self.body.addWidget(host)

    def set_macros(self, macros: list[dict]) -> None:
        while self._grid.count():
            item = self._grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        for index, macro in enumerate(macros):
            button = make_button(macro["label"], "default")
            button.setMinimumSize(120, 42)
            button.setToolTip(macro["command"])
            button.clicked.connect(lambda _=False, m=macro: self._on_run(m))
            self._grid.addWidget(button, index // 2, index % 2)
        self.adjustSize()


class MacroPadTool(ScrollPage):
    title = "Macro Keyboard"
    subtitle = "Custom floating buttons that type text or fire shortcuts"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self.sim = KeyboardSimulator()
        self._pad: MacroPad | None = None
        self.macros = self._load()

        card = SectionCard("Macro keys", "Shown on a floating pad")
        add_button = make_button("Add key", "ghost", "plus")
        add_button.clicked.connect(self._add)
        card.add_trailing(add_button)

        show_button = make_button("Show macro pad", "primary", "keyboard")
        show_button.clicked.connect(self._show_pad)
        card.body.addWidget(row(show_button))

        self.list_host = QWidget()
        self.list_layout = QVBoxLayout(self.list_host)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(8)
        card.body.addWidget(self.list_host)

        self.status = hint("")
        card.body.addWidget(self.status)
        card.body.addWidget(hint("The pad remembers its position; drag it by its background."))
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)
        self._rebuild()

    # -- storage -----------------------------------------------------------
    def _load(self) -> list[dict]:
        raw = str(self.controller.settings.get("macro_pad_buttons", "") or "")
        if not raw:
            return [dict(item) for item in DEFAULT_MACROS]
        try:
            data = json.loads(raw)
        except ValueError:
            return [dict(item) for item in DEFAULT_MACROS]
        macros = [
            {"label": str(item.get("label", "Macro")), "command": str(item.get("command", ""))}
            for item in data
            if isinstance(item, dict)
        ]
        return macros or [dict(item) for item in DEFAULT_MACROS]

    def _save(self) -> None:
        self.controller.settings.set("macro_pad_buttons", json.dumps(self.macros))
        if self._pad is not None:
            self._pad.set_macros(self.macros)

    # -- list --------------------------------------------------------------
    def _rebuild(self) -> None:
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        for index, macro in enumerate(self.macros):
            label = QLabel(macro["label"])
            label.setToolTip(macro["command"])
            edit = make_button("Edit", "ghost")
            edit.clicked.connect(lambda _=False, i=index: self._edit(i))
            remove = make_button("Remove", "danger")
            remove.clicked.connect(lambda _=False, i=index: self._remove(i))
            self.list_layout.addWidget(row(label, edit, remove))

    def _add(self) -> None:
        dialog = MacroEditDialog(self.window())
        if dialog.exec() == dialog.Accepted:
            self.macros.append(dialog.value())
            self._save()
            self._rebuild()

    def _edit(self, index: int) -> None:
        macro = self.macros[index]
        dialog = MacroEditDialog(self.window(), macro["label"], macro["command"])
        if dialog.exec() == dialog.Accepted:
            self.macros[index] = dialog.value()
            self._save()
            self._rebuild()

    def _remove(self, index: int) -> None:
        del self.macros[index]
        self._save()
        self._rebuild()

    # -- pad ---------------------------------------------------------------
    def _run(self, macro: dict) -> None:
        try:
            run_macro(self.sim, macro["command"])
            self.status.setText(f"Ran “{macro['label']}”.")
        except SendInputError as error:
            self.status.setText(str(error))
        except Exception as error:  # noqa: BLE001 - surfaced in the UI
            self.status.setText(f"Macro failed: {error}")

    def _show_pad(self) -> None:
        if self._pad is None:
            self._pad = MacroPad(self._run)
        self._pad.set_macros(self.macros)
        self._pad.show_persisted()

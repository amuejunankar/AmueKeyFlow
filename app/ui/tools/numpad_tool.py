"""Virtual numpad: a floating, always-on-top keypad."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QWidget

from app.engine.keyboard_simulator import KeyboardSimulator, SendInputError
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import hint, row
from app.ui.tools.pad_base import FloatingPad

VK_ENTER = 0x0D
VK_BACKSPACE = 0x08

#: (label, "text" | "vk", value)
Key = tuple[str, str, object]

LAYOUTS: dict[str, list[list[Key]]] = {
    "Calculator": [
        [("7", "text", "7"), ("8", "text", "8"), ("9", "text", "9"), ("÷", "text", "/")],
        [("4", "text", "4"), ("5", "text", "5"), ("6", "text", "6"), ("×", "text", "*")],
        [("1", "text", "1"), ("2", "text", "2"), ("3", "text", "3"), ("−", "text", "-")],
        [("0", "text", "0"), (".", "text", "."), ("+", "text", "+"), ("⌫", "vk", VK_BACKSPACE)],
        [],
    ],
    "Phone": [
        [("1", "text", "1"), ("2", "text", "2"), ("3", "text", "3")],
        [("4", "text", "4"), ("5", "text", "5"), ("6", "text", "6")],
        [("7", "text", "7"), ("8", "text", "8"), ("9", "text", "9")],
        [("*", "text", "*"), ("0", "text", "0"), ("#", "text", "#")],
        [],
    ],
    "Compact": [
        [("7", "text", "7"), ("8", "text", "8"), ("9", "text", "9")],
        [("4", "text", "4"), ("5", "text", "5"), ("6", "text", "6")],
        [("1", "text", "1"), ("2", "text", "2"), ("3", "text", "3")],
        [("0", "text", "0"), (".", "text", "."), ("⌫", "vk", VK_BACKSPACE)],
        [],
    ],
}


def _send(sim: KeyboardSimulator, kind: str, value) -> None:
    if kind == "text":
        sim.send_text(str(value))
    else:
        sim.tap(int(value))


class Numpad(FloatingPad):
    def __init__(self, on_send):
        super().__init__("Numpad", "pads/numpad")
        self._on_send = on_send
        self._grid = QGridLayout()
        self._grid.setSpacing(6)
        host = QWidget()
        host.setLayout(self._grid)
        self.body.addWidget(host)
        self.set_layout("Calculator")

    def set_layout(self, name: str) -> None:
        while self._grid.count():
            item = self._grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        rows = LAYOUTS.get(name, LAYOUTS["Calculator"])
        columns = max((len(r) for r in rows), default=4)
        for row_index, keys in enumerate(rows):
            if not keys:
                enter = make_button("Enter", "primary")
                enter.setMinimumHeight(44)
                enter.clicked.connect(
                    lambda _=False: self._on_send("vk", VK_ENTER)
                )
                self._grid.addWidget(enter, row_index, 0, 1, columns)
                continue
            for column, (label, kind, value) in enumerate(keys):
                button = make_button(label, "default")
                button.setMinimumSize(56, 44)
                button.clicked.connect(
                    lambda _=False, k=kind, v=value: self._on_send(k, v)
                )
                self._grid.addWidget(button, row_index, column)
        self.adjustSize()


class NumpadTool(ScrollPage):
    title = "Virtual Numpad"
    subtitle = "A floating keypad that types into the focused window"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self.sim = KeyboardSimulator()
        self._pad: Numpad | None = None

        card = SectionCard("Numpad", "Always on top, draggable, remembers where you left it")
        self.layout_box = QComboBox()
        self.layout_box.addItems(list(LAYOUTS))
        saved = str(self.controller.settings.get("numpad_layout", "Calculator"))
        if saved in LAYOUTS:
            self.layout_box.setCurrentText(saved)
        self.layout_box.currentTextChanged.connect(self._on_layout_changed)
        show_button = make_button("Show numpad", "primary", "keyboard")
        show_button.clicked.connect(self._show_pad)
        card.body.addWidget(row(self.layout_box, show_button))

        self.status = hint("")
        card.body.addWidget(self.status)
        card.body.addWidget(
            hint("Keys are injected with SendInput and go to whichever window has focus. "
                 "Administrator windows ignore them unless Amue KeyFlow also runs elevated.")
        )
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

    def _send(self, kind: str, value) -> None:
        try:
            _send(self.sim, kind, value)
        except SendInputError as error:
            self.status.setText(str(error))
        except Exception as error:  # noqa: BLE001 - surfaced in the UI
            self.status.setText(f"Could not send the key: {error}")

    def _on_layout_changed(self, name: str) -> None:
        self.controller.settings.set("numpad_layout", name)
        if self._pad is not None:
            self._pad.set_layout(name)

    def _show_pad(self) -> None:
        if self._pad is None:
            self._pad = Numpad(self._send)
        self._pad.set_layout(self.layout_box.currentText())
        self._pad.show_persisted()
        self.status.setText("Numpad shown — drag it by its background.")

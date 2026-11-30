"""Soundboard: a grid of the user's own WAV files."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QMessageBox, QVBoxLayout, QWidget

from app.services.soundboard import Soundboard
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.components.empty_state import EmptyState
from app.ui.tools.common import hint


class SoundboardTool(ScrollPage):
    title = "Soundboard"
    subtitle = "Play your own sounds while you work"

    COLUMNS = 3

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self.board = Soundboard()

        card = SectionCard("Your sounds", "WAV files play instantly")
        self.add_button = make_button("Add sound", "primary", "plus")
        self.add_button.clicked.connect(self._add_sound)
        card.add_trailing(self.add_button)

        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(10)
        card.body.addWidget(self.grid_host)

        self.empty = EmptyState(
            "wave",
            "No sounds yet",
            "Add a WAV file to build your own soundboard.",
            "Add your first sound",
        )
        self.empty.action.clicked.connect(self._add_sound)
        card.body.addWidget(self.empty)
        card.body.addWidget(
            hint("Right-click a sound to remove it from the board. Files stay where they are on disk.")
        )

        self.status = hint("")
        card.body.addWidget(self.status)

        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)
        self._rebuild()

    # -- library -----------------------------------------------------------
    def _add_sound(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        paths, _ = QFileDialog.getOpenFileNames(
            self, "Add sounds", "", "Wave audio (*.wav)"
        )
        added = 0
        for path in paths:
            if self.board.add(path):
                added += 1
        if paths and not added:
            self.status.setText("Only uncompressed .wav files can be added.")
        elif added:
            self.status.setText(f"Added {added} sound(s).")
        self._rebuild()

    def _play(self, sound: dict) -> None:
        ok, message = self.board.play(sound)
        self.status.setText(f"Playing {message}" if ok else message)

    def _remove(self, sound: dict) -> None:
        answer = QMessageBox.question(
            self,
            "Remove sound",
            f"Remove “{sound['name']}” from the soundboard?\n\nThe file itself is not deleted.",
        )
        if answer == QMessageBox.Yes:
            self.board.remove(sound["id"])
            self._rebuild()

    def _rebuild(self) -> None:
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

        sounds = self.board.sounds()
        self.empty.setVisible(not sounds)
        self.grid_host.setVisible(bool(sounds))
        for index, sound in enumerate(sounds):
            button = make_button(sound["name"], "default", "play")
            button.setMinimumHeight(46)
            button.setToolTip(sound["path"] + "\nRight-click to remove")
            button.clicked.connect(lambda _=False, item=sound: self._play(item))
            button.setContextMenuPolicy(Qt.CustomContextMenu)
            button.customContextMenuRequested.connect(
                lambda _pos, item=sound: self._remove(item)
            )
            self.grid.addWidget(button, index // self.COLUMNS, index % self.COLUMNS)

    def refresh(self) -> None:
        self._rebuild()

    def hideEvent(self, event):  # noqa: N802
        self.board.stop()
        super().hideEvent(event)

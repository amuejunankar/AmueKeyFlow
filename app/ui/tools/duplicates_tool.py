"""Duplicate file finder."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QHBoxLayout, QLabel, QMessageBox, QSpinBox, QVBoxLayout, QWidget

from app.services.file_tools import delete_duplicates, find_duplicates, human_size
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import FunctionWorker, PathPicker, caption, hint

MAX_GROUPS = 100


class DuplicatesTool(ScrollPage):
    title = "Duplicate Files"
    subtitle = "Find byte-identical files anywhere under a folder"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._groups: list[dict] = []
        self._worker: FunctionWorker | None = None

        card = SectionCard("Scan", "Files are matched by size, then by hash")
        self.picker = PathPicker("Folder to scan", "dir")
        card.body.addWidget(self.picker)

        options = QHBoxLayout()
        options.setSpacing(8)
        options.addWidget(QLabel("Ignore files under"))
        self.min_size = QSpinBox()
        self.min_size.setRange(0, 1024 * 1024)
        self.min_size.setValue(1)
        self.min_size.setSuffix(" KB")
        self.min_size.setFixedWidth(104)
        options.addWidget(self.min_size)
        options.addStretch(1)
        self.scan_button = make_button("Find duplicates", "primary", "search")
        self.scan_button.clicked.connect(self._scan)
        options.addWidget(self.scan_button)
        card.body.addLayout(options)

        self.status = hint("Choose a folder and scan. Large drives can take a while.")
        card.body.addWidget(self.status)
        card.body.addWidget(
            hint("Each group keeps its first file; the delete button removes the other copies.")
        )

        self.layout_main.addWidget(card)

        card.body.addWidget(caption("GROUPS"))
        self.groups_layout = QVBoxLayout()
        self.groups_layout.setSpacing(10)
        card.body.addLayout(self.groups_layout)

        self.layout_main.addStretch(1)

    # -- scanning ----------------------------------------------------------
    def _scan(self) -> None:
        root = self.picker.path()
        if not root:
            self.status.setText("Choose a folder first.")
            return
        if not Path(root).is_dir():
            self.status.setText("That folder does not exist.")
            return
        minimum = max(1, self.min_size.value()) * 1024
        self.scan_button.setEnabled(False)
        self.status.setText("Scanning…")
        self._clear_groups()
        worker = FunctionWorker(lambda: find_duplicates(root, minimum), self)
        worker.completed.connect(self._on_found)
        worker.failed.connect(self._on_failed)
        worker.finished.connect(lambda: self.scan_button.setEnabled(True))
        self._worker = worker
        worker.start()

    def _on_failed(self, message: str) -> None:
        self.status.setText(f"Scan failed: {message}")

    def _clear_groups(self) -> None:
        while self.groups_layout.count():
            item = self.groups_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

    def _on_found(self, groups) -> None:
        self._groups = list(groups)
        self._clear_groups()
        if not self._groups:
            self.status.setText("No duplicate files were found.")
            return
        wasted = sum(group["size"] * (len(group["paths"]) - 1) for group in self._groups)
        self.status.setText(
            f"{len(self._groups)} group(s) of duplicates · {human_size(wasted)} recoverable"
        )
        for group in self._groups[:MAX_GROUPS]:
            self.groups_layout.addWidget(self._build_group(group))
        if len(self._groups) > MAX_GROUPS:
            self.groups_layout.addWidget(
                hint(f"Showing the first {MAX_GROUPS} groups; scan a smaller folder to see the rest.")
            )

    def _build_group(self, group: dict) -> QWidget:
        extras = len(group["paths"]) - 1
        card = SectionCard(
            f"{human_size(group['size'])} · {len(group['paths'])} copies",
            f"{human_size(group['size'] * extras)} recoverable",
        )
        paths = group["paths"]
        for index, path in enumerate(paths):
            line = QLabel(("Keep   " if index == 0 else "Delete  ") + str(path))
            line.setProperty("muted", index == 0)
            line.setWordWrap(True)
            card.body.addWidget(line)
        button = make_button(
            f"Delete {extras} cop{'y' if extras == 1 else 'ies'}", "danger", "trash"
        )
        button.clicked.connect(lambda _=False, item=group: self._delete_group(item))
        card.add_trailing(button)
        return card

    # -- deleting ----------------------------------------------------------
    def _delete_group(self, group: dict) -> None:
        targets = group["paths"][1:]
        answer = QMessageBox.question(
            self,
            "Delete duplicates",
            f"Delete {len(targets)} file(s)?\n\nThe first copy is kept.",
        )
        if answer != QMessageBox.Yes:
            return
        removed, freed, errors = delete_duplicates(targets)
        self.status.setText(
            f"Removed {removed} file(s), freeing {human_size(freed)}."
            + (f" {len(errors)} failed." if errors else "")
        )
        for path in targets:
            if path in group["paths"]:
                group["paths"].remove(path)
        if len(group["paths"]) < 2:
            self._groups = [item for item in self._groups if item is not group]
        self._rebuild_groups()

    def _rebuild_groups(self) -> None:
        self._clear_groups()
        for group in self._groups[:MAX_GROUPS]:
            self.groups_layout.addWidget(self._build_group(group))

    def refresh(self) -> None:
        pass

    def hideEvent(self, event):  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(2000)
        super().hideEvent(event)

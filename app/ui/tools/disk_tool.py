"""Empty folder cleaner."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QHBoxLayout, QListWidget, QMessageBox, QWidget

from app.services.file_tools import delete_paths, find_empty_dirs
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import FunctionWorker, PathPicker, caption, hint


class EmptyFoldersTool(ScrollPage):
    title = "Empty Folders"
    subtitle = "Find directories that contain nothing at all"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._paths: list[Path] = []
        self._worker: FunctionWorker | None = None

        card = SectionCard("Scan", "Nothing is deleted until you confirm")
        self.picker = PathPicker("Folder to scan, for example D:\\Projects", "dir")
        card.body.addWidget(self.picker)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.scan_button = make_button("Scan folder", "primary", "search")
        self.scan_button.clicked.connect(self._scan)
        actions.addWidget(self.scan_button)
        self.delete_button = make_button("Delete empty folders", "danger", "trash")
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._delete)
        actions.addWidget(self.delete_button)
        actions.addStretch(1)
        card.body.addLayout(actions)

        self.status = hint("Choose a folder and scan to see what is empty.")
        card.body.addWidget(self.status)

        card.body.addWidget(caption("EMPTY FOLDERS"))
        self.list = QListWidget()
        self.list.setMinimumHeight(260)
        card.body.addWidget(self.list)

        self.layout_main.addWidget(card)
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
        self.scan_button.setEnabled(False)
        self.delete_button.setEnabled(False)
        self.status.setText("Scanning…")
        worker = FunctionWorker(lambda: find_empty_dirs(root), self)
        worker.completed.connect(self._on_found)
        worker.failed.connect(self._on_failed)
        worker.finished.connect(lambda: self.scan_button.setEnabled(True))
        self._worker = worker
        worker.start()

    def _on_found(self, paths) -> None:
        self._paths = list(paths)
        self.list.clear()
        for path in self._paths[:1000]:
            self.list.addItem(str(path))
        if not self._paths:
            self.status.setText("No empty folders were found.")
        else:
            extra = "" if len(self._paths) <= 1000 else f" (showing the first 1000)"
            self.status.setText(f"Found {len(self._paths)} empty folder(s){extra}.")
        self.delete_button.setEnabled(bool(self._paths))

    def _on_failed(self, message: str) -> None:
        self.status.setText(f"Scan failed: {message}")

    # -- deleting ----------------------------------------------------------
    def _delete(self) -> None:
        if not self._paths:
            return
        answer = QMessageBox.question(
            self,
            "Delete empty folders",
            f"Delete {len(self._paths)} empty folder(s)?\n\n"
            "Only directories that are still empty will be removed.",
        )
        if answer != QMessageBox.Yes:
            return
        removed, errors = delete_paths(self._paths)
        self._paths = []
        self.list.clear()
        self.delete_button.setEnabled(False)
        if errors:
            self.status.setText(f"Removed {removed} folder(s); {len(errors)} could not be removed.")
            for message in errors[:5]:
                self.list.addItem(message)
        else:
            self.status.setText(f"Removed {removed} empty folder(s).")

    def refresh(self) -> None:
        pass

    def hideEvent(self, event):  # noqa: N802
        if self._worker is not None and self._worker.isRunning():
            self._worker.wait(2000)
        super().hideEvent(event)

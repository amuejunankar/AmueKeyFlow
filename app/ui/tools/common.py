"""Shared widgets for the Tools hub pages."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, QThread, Signal
from PySide6.QtGui import QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.ui.components.buttons import make_button
from app.ui.theme import color, palette


def caption(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("SectionTitle")
    return label


def hint(text: str = "") -> QLabel:
    label = QLabel(text)
    label.setProperty("muted", True)
    label.setWordWrap(True)
    return label


def field_label(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("FieldLabel")
    return label


class PathPicker(QWidget):
    """Line edit plus a Browse button, for folders or single files."""

    changed = Signal(str)

    def __init__(
        self,
        placeholder: str = "",
        mode: str = "dir",
        file_filter: str = "",
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._mode = mode
        self._filter = file_filter
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self.edit = QLineEdit()
        self.edit.setPlaceholderText(placeholder)
        self.edit.textChanged.connect(self.changed.emit)
        layout.addWidget(self.edit, 1)
        self.button = make_button("Choose…", "ghost")
        self.button.clicked.connect(self._browse)
        layout.addWidget(self.button)

    def _browse(self) -> None:
        start = self.edit.text().strip()
        if self._mode == "dir":
            chosen = QFileDialog.getExistingDirectory(self, "Choose a folder", start)
        else:
            chosen, _ = QFileDialog.getOpenFileName(
                self, "Choose a file", start, self._filter or "All files (*)"
            )
        if chosen:
            self.edit.setText(chosen)

    def path(self) -> str:
        return self.edit.text().strip()

    def set_path(self, value: str) -> None:
        self.edit.setText(value)


class Sparkline(QWidget):
    """A compact line chart with a soft fill, drawn from a rolling buffer."""

    def __init__(self, maximum: float = 100.0, capacity: int = 90, parent: QWidget | None = None):
        super().__init__(parent)
        self._values: list[float] = []
        self._maximum = max(1e-6, float(maximum))
        self._capacity = max(2, capacity)
        self.setMinimumHeight(56)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def push(self, value: float) -> None:
        try:
            self._values.append(max(0.0, float(value)))
        except (TypeError, ValueError):
            return
        if len(self._values) > self._capacity:
            del self._values[: len(self._values) - self._capacity]
        self.update()

    def clear(self) -> None:
        self._values.clear()
        self.update()

    def values(self) -> list[float]:
        return list(self._values)

    def set_maximum(self, maximum: float) -> None:
        self._maximum = max(1e-6, float(maximum))
        self.update()

    def paintEvent(self, event):  # noqa: N802
        p = palette()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        painter.setPen(QPen(color(p["white"], 18), 1))
        for index in range(1, 4):
            y = rect.top() + rect.height() * index / 4
            painter.drawLine(rect.left(), y, rect.right(), y)

        if len(self._values) < 2:
            painter.end()
            return

        accent = p["accent"]["primary"]
        step = rect.width() / max(1, self._capacity - 1)
        offset = len(self._values) - 1
        path = QPainterPath()
        first_x = 0.0
        for index, value in enumerate(self._values):
            x = rect.right() - (offset - index) * step
            ratio = min(1.0, value / self._maximum)
            y = rect.bottom() - ratio * (rect.height() - 6) - 3
            if index == 0:
                path.moveTo(x, y)
                first_x = x
            else:
                path.lineTo(x, y)

        fill = QPainterPath(path)
        fill.lineTo(rect.right(), rect.bottom())
        fill.lineTo(first_x, rect.bottom())
        fill.closeSubpath()
        painter.setPen(Qt.NoPen)
        painter.setBrush(color(accent, 44))
        painter.drawPath(fill)

        painter.setPen(QPen(color(accent, 235), 1.8))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
        painter.end()


class FunctionWorker(QThread):
    """Runs one callable off the UI thread."""

    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, function, parent: QWidget | None = None):
        super().__init__(parent)
        self._function = function

    def run(self) -> None:  # pragma: no cover - thread body
        try:
            result = self._function()
        except Exception as error:  # noqa: BLE001 - surfaced in the UI
            self.failed.emit(str(error))
            return
        self.completed.emit(result)


def row(*widgets: QWidget, spacing: int = 8) -> QWidget:
    container = QWidget()
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(spacing)
    for widget in widgets:
        layout.addWidget(widget)
    return container


def stack(*widgets: QWidget, spacing: int = 8) -> QWidget:
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(spacing)
    for widget in widgets:
        layout.addWidget(widget)
    return container

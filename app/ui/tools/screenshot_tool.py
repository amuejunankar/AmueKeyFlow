"""Quick screenshot: capture the screen and put it on the clipboard."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QCursor, QGuiApplication, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import hint, row


def _screen_at_cursor():
    return QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()


def _copy_to_clipboard(pixmap: QPixmap) -> str:
    QApplication.clipboard().setPixmap(pixmap)
    return f"Copied {pixmap.width()} × {pixmap.height()} px to the clipboard."


class RegionOverlay(QWidget):
    """Full-screen rubber band drawn over a frozen screenshot."""

    selected = Signal(QPixmap)
    closed = Signal()

    def __init__(self, screenshot: QPixmap, geometry: QRect):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self._shot = screenshot
        self._origin: QPoint | None = None
        self._current = QPoint()
        self.setGeometry(geometry)
        self.setCursor(Qt.CrossCursor)

    def _source(self, band: QRect) -> QRect:
        ratio = self._shot.devicePixelRatio() or 1.0
        return QRect(
            int(band.x() * ratio),
            int(band.y() * ratio),
            max(1, int(band.width() * ratio)),
            max(1, int(band.height() * ratio)),
        )

    def paintEvent(self, event):  # noqa: N802
        painter = QPainter(self)
        painter.drawPixmap(self.rect(), self._shot, self._source(self.rect()))
        painter.fillRect(self.rect(), QColor(0, 0, 0, 120))
        if self._origin is not None:
            band = QRect(self._origin, self._current).normalized()
            painter.drawPixmap(band, self._shot, self._source(band))
            painter.setPen(QPen(QColor("#8AB4F8"), 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawRect(band.adjusted(0, 0, -1, -1))
        painter.end()

    def mousePressEvent(self, event):  # noqa: N802
        if event.button() == Qt.RightButton:
            self.close()
            return
        self._origin = event.position().toPoint()
        self._current = self._origin
        self.update()

    def mouseMoveEvent(self, event):  # noqa: N802
        if self._origin is not None:
            self._current = event.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, event):  # noqa: N802
        if self._origin is None:
            return
        band = QRect(self._origin, event.position().toPoint()).normalized()
        self.close()
        if band.width() >= 8 and band.height() >= 8:
            crop = self._shot.copy(self._source(band))
            crop.setDevicePixelRatio(1.0)
            self.selected.emit(crop)

    def keyPressEvent(self, event):  # noqa: N802
        if event.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):  # noqa: N802
        self.closed.emit()
        super().closeEvent(event)


class ScreenshotTool(ScrollPage):
    title = "Quick Screenshot"
    subtitle = "Capture the screen and copy it to the clipboard"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._overlay: RegionOverlay | None = None

        card = SectionCard("Capture", "Straight to the clipboard — nothing is written to disk")
        self.full_button = make_button("Copy full screen", "primary", "copy")
        self.full_button.clicked.connect(self._capture_full)
        self.region_button = make_button("Copy a region…", "default")
        self.region_button.clicked.connect(self._capture_region)
        card.body.addWidget(row(self.full_button, self.region_button))
        self.status = hint("")
        card.body.addWidget(self.status)
        self.layout_main.addWidget(card)

        tips = SectionCard("How it behaves", "")
        tips.body.addWidget(hint("Drag to select a region, release to copy. Esc or right-click cancels."))
        tips.body.addWidget(hint("Window and cursor are hidden first, so they are not in the shot."))
        tips.body.addWidget(
            hint("The capture is taken from the screen under the mouse pointer.")
        )
        self.layout_main.addWidget(tips)
        self.layout_main.addStretch(1)

    # -- capture -----------------------------------------------------------
    def _with_window_hidden(self, callback) -> None:
        window = getattr(self.controller, "window", None)
        if window is not None and window.isVisible():
            window.hide()
            QTimer.singleShot(220, callback)
        else:
            QTimer.singleShot(60, callback)

    def _restore_window(self) -> None:
        window = getattr(self.controller, "window", None)
        if window is not None:
            window.show()

    def _capture_full(self) -> None:
        def grab() -> None:
            screen = _screen_at_cursor()
            pixmap = screen.grabWindow(0) if screen is not None else QPixmap()
            self._restore_window()
            if pixmap.isNull():
                self.status.setText("The screen could not be captured.")
                return
            self.status.setText(_copy_to_clipboard(pixmap))

        self._with_window_hidden(grab)

    def _capture_region(self) -> None:
        def grab() -> None:
            screen = _screen_at_cursor()
            shot = screen.grabWindow(0) if screen is not None else QPixmap()
            if shot.isNull():
                self._restore_window()
                self.status.setText("The screen could not be captured.")
                return
            overlay = RegionOverlay(shot, screen.geometry())
            overlay.selected.connect(self._region_selected)
            overlay.closed.connect(self._restore_window)
            self._overlay = overlay
            overlay.show()
            overlay.raise_()
            overlay.activateWindow()
            overlay.setFocus()

        self._with_window_hidden(grab)

    def _region_selected(self, pixmap: QPixmap) -> None:
        self.status.setText(_copy_to_clipboard(pixmap))
        self._restore_window()

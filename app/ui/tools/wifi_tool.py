"""Wi-Fi signal monitor and sharing QR code."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget

from app.services import qr_code
from app.services.tools_platform import wifi_password, wifi_qr_payload, wifi_status
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.tools.common import Sparkline, field_label, hint


def qr_pixmap(matrix: list[list[bool]], module: int = 5, quiet: int = 4) -> QPixmap:
    size = (len(matrix) + quiet * 2) * module
    image = QImage(size, size, QImage.Format_RGB32)
    image.fill(QColor("#FFFFFF"))
    painter = QPainter(image)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#000000"))
    for row_index, row in enumerate(matrix):
        for col_index, dark in enumerate(row):
            if dark:
                painter.drawRect(
                    (col_index + quiet) * module,
                    (row_index + quiet) * module,
                    module,
                    module,
                )
    painter.end()
    return QPixmap.fromImage(image)


class WifiTool(ScrollPage):
    title = "Wi-Fi"
    subtitle = "Signal strength, link details and a sharing QR code"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._ssid = ""

        signal_card = SectionCard("Signal", "Refreshes every two seconds")
        self.signal_value = QLabel("—")
        self.signal_value.setObjectName("StatValue")
        self.signal_value.setStyleSheet("font-size: 40px; font-weight: 600;")
        signal_card.body.addWidget(self.signal_value)

        self.graph = Sparkline(100, capacity=60)
        self.graph.setMinimumHeight(96)
        signal_card.body.addWidget(self.graph)

        self.details = hint("")
        signal_card.body.addWidget(self.details)
        self.layout_main.addWidget(signal_card)

        qr_card = SectionCard("Share this network", "Scan the code with a phone")
        qr_card.body.addWidget(field_label("NETWORK NAME (SSID)"))
        self.ssid_edit = QLineEdit()
        self.ssid_edit.setPlaceholderText("Network name")
        qr_card.body.addWidget(self.ssid_edit)

        qr_card.body.addWidget(field_label("PASSWORD"))
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Leave empty for an open network")
        self.password_edit.setEchoMode(QLineEdit.Password)
        qr_card.body.addWidget(self.password_edit)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        fill_button = make_button("Use current network", "ghost")
        fill_button.clicked.connect(self._fill_from_link)
        actions.addWidget(fill_button)
        generate = make_button("Generate QR", "primary", "copy")
        generate.clicked.connect(self._generate)
        actions.addWidget(generate)
        actions.addStretch(1)
        qr_card.body.addLayout(actions)

        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignCenter)
        self.qr_label.setMinimumHeight(220)
        self.qr_label.setVisible(False)
        qr_card.body.addWidget(self.qr_label)
        self.qr_status = hint("The code never leaves this computer.")
        qr_card.body.addWidget(self.qr_status)

        self.layout_main.addWidget(qr_card)
        self.layout_main.addStretch(1)

        self._timer = QTimer(self)
        self._timer.setInterval(2000)
        self._timer.timeout.connect(self._poll)

    # -- polling -----------------------------------------------------------
    def refresh(self) -> None:
        self._poll()

    def _poll(self) -> None:
        info = wifi_status()
        signal = int(info.get("signal", 0))
        self.signal_value.setText(f"{signal}%" if info.get("connected") else "—")
        self.graph.push(signal if info.get("connected") else 0)
        if info.get("error"):
            self.details.setText(info["error"])
        elif info.get("connected"):
            parts = [f"Connected to {info.get('ssid') or 'a network'}"]
            if info.get("channel"):
                parts.append(f"channel {info['channel']}")
            if info.get("radio"):
                parts.append(info["radio"])
            if info.get("bssid"):
                parts.append(info["bssid"])
            self.details.setText(" · ".join(parts))
        else:
            self.details.setText("No wireless network is connected.")
        if info.get("ssid") and not self._ssid:
            self._ssid = info["ssid"]
            self.ssid_edit.setText(self._ssid)

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._timer.start()
        self._poll()

    def hideEvent(self, event):  # noqa: N802
        self._timer.stop()
        super().hideEvent(event)

    # -- QR ----------------------------------------------------------------
    def _fill_from_link(self) -> None:
        info = wifi_status()
        if info.get("ssid"):
            self._ssid = info["ssid"]
            self.ssid_edit.setText(info["ssid"])
            password = wifi_password(info["ssid"])
            if password:
                self.password_edit.setText(password)
                self.qr_status.setText("Password read from the saved Windows profile.")
            else:
                self.qr_status.setText("No saved password was found; type it in.")
        else:
            self.qr_status.setText("No wireless network is connected.")

    def _generate(self) -> None:
        ssid = self.ssid_edit.text().strip()
        if not ssid:
            self.qr_status.setText("Enter a network name first.")
            return
        payload = wifi_qr_payload(ssid, self.password_edit.text())
        try:
            matrix = qr_code.encode(payload)
        except ValueError as error:
            self.qr_status.setText(str(error))
            return
        pixmap = qr_pixmap(matrix)
        self.qr_label.setPixmap(pixmap)
        self.qr_label.setVisible(True)
        self.qr_status.setText("Scan with a phone camera to join the network.")

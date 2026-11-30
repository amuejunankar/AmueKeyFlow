"""DNS switcher."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QWidget

from app.services.tools_platform import (
    DNS_PROVIDERS,
    adapter_dns,
    is_admin,
    network_adapters,
    set_adapter_dns,
)
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import Banner, SectionCard
from app.ui.tools.common import field_label, hint


class DnsTool(ScrollPage):
    title = "DNS Switcher"
    subtitle = "Point a network adapter at a faster resolver"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._adapters: list[dict] = []

        if not is_admin():
            banner = Banner(
                "Changing DNS needs administrator rights. Restart Amue KeyFlow as administrator "
                "to apply changes; you can still see the current servers here.",
                "warn",
            )
            self.layout_main.addWidget(banner)

        card = SectionCard("Resolver", "Applied to the selected adapter only")
        card.body.addWidget(field_label("ADAPTER"))
        adapter_row = QHBoxLayout()
        adapter_row.setSpacing(8)
        self.adapter_box = QComboBox()
        self.adapter_box.currentIndexChanged.connect(self._on_adapter_changed)
        adapter_row.addWidget(self.adapter_box, 1)
        refresh = make_button("Refresh", "ghost")
        refresh.clicked.connect(self.refresh)
        adapter_row.addWidget(refresh)
        card.body.addLayout(adapter_row)

        self.current_label = hint("—")
        card.body.addWidget(self.current_label)

        card.body.addWidget(field_label("PROVIDER"))
        self.provider_box = QComboBox()
        for name, servers in DNS_PROVIDERS:
            label = name if not servers else f"{name} · {', '.join(servers)}"
            self.provider_box.addItem(label, servers)
        card.body.addWidget(self.provider_box)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        apply_button = make_button("Apply DNS", "primary", "check")
        apply_button.clicked.connect(self._apply)
        actions.addWidget(apply_button)
        actions.addStretch(1)
        card.body.addLayout(actions)

        self.status = hint("")
        card.body.addWidget(self.status)
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

    # -- data --------------------------------------------------------------
    def refresh(self) -> None:
        current = self.adapter_box.currentText()
        self._adapters = network_adapters()
        self.adapter_box.blockSignals(True)
        self.adapter_box.clear()
        for adapter in self._adapters:
            self.adapter_box.addItem(adapter["name"])
        self.adapter_box.blockSignals(False)
        if current:
            index = self.adapter_box.findText(current)
            if index >= 0:
                self.adapter_box.setCurrentIndex(index)
        if not self._adapters:
            self.current_label.setText("No connected adapter was found.")
        else:
            self._on_adapter_changed(self.adapter_box.currentIndex())

    def _on_adapter_changed(self, index: int) -> None:
        if index < 0 or index >= len(self._adapters):
            return
        name = self._adapters[index]["name"]
        servers = adapter_dns(name)
        self.current_label.setText(
            f"Current DNS: {', '.join(servers)}" if servers else "Current DNS: automatic (DHCP)"
        )

    def _apply(self) -> None:
        index = self.adapter_box.currentIndex()
        if index < 0 or index >= len(self._adapters):
            self.status.setText("Choose an adapter first.")
            return
        name = self._adapters[index]["name"]
        servers = self.provider_box.currentData()
        ok, output = set_adapter_dns(name, servers)
        if ok:
            self.status.setText(
                f"{name} now uses {', '.join(servers)}." if servers else f"{name} uses automatic DNS."
            )
            self._on_adapter_changed(index)
        else:
            self.status.setText(
                output.strip()[:220] or "Windows refused the change. Run as administrator and retry."
            )

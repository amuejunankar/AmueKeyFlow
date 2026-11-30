"""Bandwidth limiter for a single application."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QSpinBox, QWidget

from app.services.tools_platform import (
    apply_throttle,
    is_admin,
    qos_policies,
    remove_throttle,
)
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import Banner, SectionCard
from app.ui.tools.common import PathPicker, caption, field_label, hint


class BandwidthTool(ScrollPage):
    title = "Bandwidth Limiter"
    subtitle = "Cap how much bandwidth one application can use"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._policies: list[dict] = []

        if not is_admin():
            self.layout_main.addWidget(
                Banner(
                    "Applying limits needs administrator rights. Restart Amue KeyFlow as "
                    "administrator to change them.",
                    "warn",
                )
            )

        card = SectionCard("New limit", "Windows QoS throttles the selected program")
        card.body.addWidget(field_label("APPLICATION"))
        self.picker = PathPicker("Path to an .exe", "file", "Programs (*.exe)")
        card.body.addWidget(self.picker)

        speed = QHBoxLayout()
        speed.setSpacing(8)
        speed.addWidget(QLabel("Limit"))
        self.limit = QSpinBox()
        self.limit.setRange(8, 1024 * 1024)
        self.limit.setValue(512)
        self.limit.setSuffix(" KB/s")
        self.limit.setFixedWidth(140)
        speed.addWidget(self.limit)
        speed.addStretch(1)
        card.body.addLayout(speed)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        apply_button = make_button("Apply limit", "primary", "check")
        apply_button.clicked.connect(self._apply)
        actions.addWidget(apply_button)
        remove_button = make_button("Remove selected", "danger", "trash")
        remove_button.clicked.connect(self._remove_selected)
        actions.addWidget(remove_button)
        actions.addStretch(1)
        card.body.addLayout(actions)

        self.status = hint("Limits survive until you remove them or restart Windows.")
        card.body.addWidget(self.status)

        card.body.addWidget(caption("ACTIVE LIMITS"))
        self.list = QListWidget()
        self.list.setMinimumHeight(160)
        card.body.addWidget(self.list)

        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)

    # -- data --------------------------------------------------------------
    def refresh(self) -> None:
        self._policies = qos_policies()
        self.list.clear()
        for policy in self._policies:
            rate = policy["bits"] / 8 / 1024 if policy["bits"] else 0
            name = Path(policy["app"]).name or policy["app"]
            self.list.addItem(f"{name} · {rate:.0f} KB/s · {policy['name']}")
        if not self._policies:
            self.list.addItem("No limits are active.")

    def _apply(self) -> None:
        exe = self.picker.path()
        if not exe or not Path(exe).is_file():
            self.status.setText("Choose an application first.")
            return
        name = f"AmueKeyFlow-{Path(exe).stem}"
        ok, output = apply_throttle(name, exe, self.limit.value())
        if ok:
            self.status.setText(f"{Path(exe).name} limited to {self.limit.value()} KB/s.")
        else:
            self.status.setText(output.strip()[:220] or "Windows refused the policy.")
        self.refresh()

    def _remove_selected(self) -> None:
        row = self.list.currentRow()
        if row < 0 or row >= len(self._policies):
            self.status.setText("Select a limit to remove.")
            return
        policy = self._policies[row]
        ok, output = remove_throttle(policy["name"])
        if ok:
            self.status.setText(f"Removed the limit on {Path(policy['app']).name}.")
        else:
            self.status.setText(output.strip()[:220] or "Windows refused to remove the policy.")
        self.refresh()

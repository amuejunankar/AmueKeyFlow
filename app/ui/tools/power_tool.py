"""Power plan switcher."""

from __future__ import annotations

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from app.services.tools_platform import power_plans, set_power_plan
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard
from app.ui.components.chips import Pill
from app.ui.tools.common import hint


class PowerTool(ScrollPage):
    title = "Power Plans"
    subtitle = "Switch what Windows optimises for"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        card = SectionCard("Windows power plans", "Takes effect immediately")
        self.rows_host = QWidget()
        self.rows = QVBoxLayout(self.rows_host)
        self.rows.setContentsMargins(0, 0, 0, 0)
        self.rows.setSpacing(6)
        card.body.addWidget(self.rows_host)
        self.status = hint("")
        card.body.addWidget(self.status)
        self.layout_main.addWidget(card)
        self.layout_main.addStretch(1)
        self.refresh()

    def refresh(self) -> None:
        while self.rows.count():
            item = self.rows.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

        plans = power_plans()
        if not plans:
            self.status.setText("Windows did not report any power plans on this machine.")
            return
        self.status.setText("")
        for plan in plans:
            self.rows.addWidget(self._plan_row(plan))

    def _plan_row(self, plan: dict) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(8)
        name = QLabel(plan["name"] or plan["guid"])
        label_font = name.font()
        label_font.setWeight(QFont.Weight.DemiBold if plan["active"] else QFont.Weight.Normal)
        name.setFont(label_font)
        layout.addWidget(name)
        if plan["active"]:
            layout.addWidget(Pill("ACTIVE", "success", compact=True))
        layout.addStretch(1)
        button = make_button("Switch", "primary" if not plan["active"] else "ghost")
        button.setEnabled(not plan["active"])
        button.clicked.connect(
            lambda _=False, guid=plan["guid"], label=name.text(): self._switch(guid, label)
        )
        layout.addWidget(button)
        return row

    def _switch(self, guid: str, label: str) -> None:
        ok, output = set_power_plan(guid)
        if ok:
            self.status.setText(f"Switched to {label}.")
        else:
            self.status.setText(output.strip()[:220] or "Windows refused the change.")
        self.refresh()

"""Dashboard overview page."""

from __future__ import annotations

from datetime import datetime, timezone

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from app.constants import APP_VERSION, RELEASE_HIGHLIGHTS
from app.ui.base_page import ScrollPage
from app.ui.components.buttons import make_button
from app.ui.components.cards import SectionCard, StatCard
from app.ui.components.chips import Pill
from app.ui.components.empty_state import EmptyState
from app.ui.components.mapping_row import MappingRow
from app.ui.components.toggle import ToggleSwitch


def _local_midnight_iso() -> str:
    """Midnight today in local time, expressed in UTC like the activity rows."""
    start = datetime.now().astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
    return start.astimezone(timezone.utc).isoformat(timespec="seconds")


def _human_age(seconds: float) -> str:
    seconds = max(0, int(seconds))
    if seconds < 60:
        return f"{seconds}s ago"
    if seconds < 3600:
        return f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    return f"{seconds // 86400}d ago"


class DashboardPage(ScrollPage):
    title = "Dashboard"
    subtitle = "Overview of your keyboard workspace"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self._syncing = False
        self._last_fired: tuple[datetime, str] | None = None
        self.layout_main.setSpacing(16)

        self.whats_new_card = self._build_whats_new()
        self.layout_main.addWidget(self.whats_new_card)

        self._layout_state: tuple[int, bool] | None = None
        self.stats_grid = QGridLayout()
        self.stats_grid.setSpacing(16)
        self.total_card = StatCard("Mappings", "keyboard")
        self.profile_card = StatCard("Active profile", "profiles")
        self.status_card = StatCard("Status", "power")
        self.fired_card = StatCard("Fired today", "activity")
        self.stat_cards = (self.total_card, self.profile_card, self.status_card, self.fired_card)
        self.layout_main.addLayout(self.stats_grid)

        self.columns_grid = QGridLayout()
        self.columns_grid.setSpacing(18)

        self.recent_card = SectionCard("Recent mappings", "Last created or edited")
        self.create_button = make_button("New mapping", "primary", "plus")
        self.create_button.clicked.connect(self.controller.create_mapping)
        self.recent_card.add_trailing(self.create_button)
        self.recent_body = self.recent_card.body
        self.recent_empty = EmptyState(
            "keyboard",
            "No mappings yet",
            "Create your first mapping to get started.",
            "Create your first mapping",
        )
        self.recent_empty.action.clicked.connect(self.controller.create_mapping)
        self.recent_body.addWidget(self.recent_empty)
        self.recent_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.side_widget = QWidget()
        side = QVBoxLayout(self.side_widget)
        side.setContentsMargins(0, 0, 0, 0)
        side.setSpacing(16)
        engine_card = SectionCard("Engine", "Live status")
        self.engine_pill = Pill("STARTING", "muted", compact=True)
        engine_card.add_trailing(self.engine_pill)
        self.engine_text = QLabel("")
        self.engine_text.setProperty("muted", True)
        self.engine_text.setWordWrap(True)
        engine_card.body.addWidget(self.engine_text)
        self.last_fired_label = QLabel("")
        self.last_fired_label.setProperty("muted", True)
        self.last_fired_label.setWordWrap(True)
        engine_card.body.addWidget(self.last_fired_label)
        hotkey = QLabel("CTRL+ALT+SHIFT+F12 stops interception instantly.")
        hotkey.setProperty("muted", True)
        hotkey.setWordWrap(True)
        engine_card.body.addWidget(hotkey)
        self.emergency_button = make_button("Emergency stop", "danger", "power")
        self.emergency_button.setToolTip("Disable interception immediately and restore the normal keyboard")
        self.emergency_button.clicked.connect(self.controller.emergency_stop)
        engine_card.body.addWidget(self.emergency_button)
        side.addWidget(engine_card, 0, Qt.AlignTop)

        caffeine_card = SectionCard("Caffeine", "Keep the screen awake")
        self.caffeine_pill = Pill("OFF", "muted", compact=True)
        caffeine_card.add_trailing(self.caffeine_pill)
        caffeine_row = QWidget()
        caffeine_layout = QHBoxLayout(caffeine_row)
        caffeine_layout.setContentsMargins(0, 0, 0, 0)
        caffeine_layout.setSpacing(12)
        self.caffeine_text = QLabel("")
        self.caffeine_text.setProperty("muted", True)
        self.caffeine_text.setWordWrap(True)
        caffeine_layout.addWidget(self.caffeine_text, 1)
        self.caffeine_toggle = ToggleSwitch(False)
        self.caffeine_toggle.toggled.connect(self._on_caffeine_toggled)
        caffeine_layout.addWidget(self.caffeine_toggle)
        caffeine_card.body.addWidget(caffeine_row)
        side.addWidget(caffeine_card, 0, Qt.AlignTop)
        side.addStretch(1)

        self.layout_main.addLayout(self.columns_grid, 1)
        self._relayout()

        # Keeps "Last fired 3m ago" honest while the page is on screen.
        self._fired_timer = QTimer(self)
        self._fired_timer.setInterval(15000)
        self._fired_timer.timeout.connect(self._tick_last_fired)

    # -- responsive layout -------------------------------------------------
    def _relayout(self) -> None:
        """Reflow the stats and columns for the space this page actually has."""
        width = self.width()
        stats_columns = 4 if width >= 880 else 2
        stacked = width < 780
        state = (stats_columns, stacked)
        if state == self._layout_state:
            return
        self._layout_state = state

        for card in self.stat_cards:
            self.stats_grid.removeWidget(card)
        for index, card in enumerate(self.stat_cards):
            self.stats_grid.addWidget(card, index // stats_columns, index % stats_columns)
        for column in range(4):
            self.stats_grid.setColumnStretch(column, 1 if column < stats_columns else 0)

        self.columns_grid.removeWidget(self.recent_card)
        self.columns_grid.removeWidget(self.side_widget)
        if stacked:
            self.columns_grid.addWidget(self.recent_card, 0, 0, 1, 2)
            self.columns_grid.addWidget(self.side_widget, 1, 0, 1, 2)
            self.columns_grid.setColumnStretch(0, 1)
            self.columns_grid.setColumnStretch(1, 0)
        else:
            self.columns_grid.addWidget(self.recent_card, 0, 0)
            self.columns_grid.addWidget(self.side_widget, 0, 1)
            self.columns_grid.setColumnStretch(0, 3)
            self.columns_grid.setColumnStretch(1, 1)

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._relayout()

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._fired_timer.start()
        self._relayout()

    def hideEvent(self, event):  # noqa: N802
        self._fired_timer.stop()
        super().hideEvent(event)

    # -- what's new --------------------------------------------------------
    def _build_whats_new(self) -> SectionCard:
        card = SectionCard(f"What's new in {APP_VERSION}", "Shown once")
        for bullet in RELEASE_HIGHLIGHTS.get(APP_VERSION, []):
            line = QLabel(f"·  {bullet}")
            line.setProperty("muted", True)
            line.setWordWrap(True)
            card.body.addWidget(line)
        dismiss = make_button("Got it", "ghost")
        dismiss.clicked.connect(self._dismiss_whats_new)
        card.add_trailing(dismiss)
        card.setVisible(False)
        return card

    def _sync_whats_new(self) -> None:
        highlights = RELEASE_HIGHLIGHTS.get(APP_VERSION, [])
        seen = str(self.controller.settings.get("seen_version", "") or "")
        self.whats_new_card.setVisible(bool(highlights) and seen != APP_VERSION)

    def _dismiss_whats_new(self) -> None:
        self.controller.settings.set("seen_version", APP_VERSION)
        self.whats_new_card.setVisible(False)

    # -- live firing -------------------------------------------------------
    def note_mapping_fired(self, payload: dict) -> None:
        """Called from the engine event bridge for every successful fire."""
        fired = " → ".join(
            part for part in (str(payload.get("input", "")), str(payload.get("output", ""))) if part
        )
        self._last_fired = (
            datetime.now(timezone.utc),
            fired or str(payload.get("name", "") or "mapping"),
        )
        self._update_last_fired()

    def _tick_last_fired(self) -> None:
        if self._last_fired is not None and self.isVisible():
            self._update_last_fired()

    def _update_last_fired(self) -> None:
        if self._last_fired is None:
            self.last_fired_label.setText("Nothing has fired yet since you opened the app.")
            return
        when, text = self._last_fired
        age = (datetime.now(timezone.utc) - when).total_seconds()
        self.last_fired_label.setText(f"Last fired {_human_age(age)} · {text}")

    def _refresh_fired(self) -> None:
        if not self.controller.settings.get_bool("activity_logging", True):
            self.fired_card.set_value("—", "Activity logging is off")
        else:
            try:
                count = self.controller.db.count_activity_since(_local_midnight_iso())
            except Exception:
                count = 0
            self.fired_card.set_value(str(count), "Mappings fired since midnight")
        self._update_last_fired()

    # -- refresh -----------------------------------------------------------
    def refresh(self) -> None:
        total, active = self.controller.db.count_mappings()
        self.total_card.set_value(str(total), f"{active} enabled")
        profile = self.controller.profiles.active
        self.profile_card.set_value(profile.name, f"{len(self.controller.profiles.active_mappings())} mapping(s)")

        status = self.controller.engine.status()
        if status["emergency"]:
            self.status_card.set_value("Stopped", "Emergency stop active")
            self.engine_pill.set_text("STOPPED")
            self.engine_pill.set_tone("danger")
            self.engine_text.setText("Interception is off and your keyboard is back to normal. Recover the engine from Settings.")
        elif status["running"] and status["enabled"] and not status["paused"]:
            self.status_card.set_value("Running", "Mappings are live")
            self.engine_pill.set_text("LIVE")
            self.engine_pill.set_tone("success")
            self.engine_text.setText(f"Hook active · {active} mapping(s) firing in {profile.name}.")
        elif status["running"] and status["paused"]:
            self.status_card.set_value("Paused", "Keys pass through")
            self.engine_pill.set_text("PAUSED")
            self.engine_pill.set_tone("warning")
            self.engine_text.setText("Mappings are paused until you resume them from the top bar.")
        elif status["running"]:
            self.status_card.set_value("Idle", "Mappings disabled")
            self.engine_pill.set_text("IDLE")
            self.engine_pill.set_tone("warning")
            self.engine_text.setText("The hook is running but all mappings are disabled.")
        else:
            self.status_card.set_value("Stopped", "Keyboard hook idle")
            self.engine_pill.set_text("OFFLINE")
            self.engine_pill.set_tone("muted")
            self.engine_text.setText(status["error"][:120] or "The keyboard hook is not running. Enable the engine in Settings.")

        self._sync_whats_new()
        self._refresh_fired()
        self._sync_caffeine()
        self._refresh_recent()

    def _on_caffeine_toggled(self, checked: bool) -> None:
        if self._syncing:
            return
        self.controller.set_caffeine(bool(checked))

    def _sync_caffeine(self) -> None:
        power = self.controller.power
        enabled = power.is_enabled()
        self._syncing = True
        try:
            self.caffeine_toggle.setChecked(enabled, animate=False)
        finally:
            self._syncing = False
        self.caffeine_pill.set_text("ON" if enabled else "OFF")
        self.caffeine_pill.set_tone("success" if enabled else "muted")
        self.caffeine_text.setText(
            "The display and this computer stay awake until you switch it off."
            if enabled
            else "Stops Windows from turning off the display or sleeping while you work."
        )

    def _refresh_recent(self) -> None:
        while self.recent_body.count():
            item = self.recent_body.takeAt(0)
            widget = item.widget()
            if widget is not None and widget is not self.recent_empty:
                # Hide before the deferred delete, otherwise the old row keeps
                # painting over the freshly built list for one event-loop turn.
                widget.hide()
                widget.deleteLater()
        recent = self.controller.db.recent_mappings(5)
        self.recent_empty.setVisible(not recent)
        if not recent:
            self.recent_body.addWidget(self.recent_empty)
            return
        for mapping in recent:
            row = MappingRow(self.controller, mapping, actions=("edit", "delete"))
            self.recent_body.addWidget(row)

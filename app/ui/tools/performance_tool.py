"""Live performance graphs: CPU, memory, network and GPU."""

from __future__ import annotations

from PySide6.QtCore import QThread, QTimer, Signal
from PySide6.QtWidgets import QApplication, QGridLayout, QLabel, QWidget

from app.services.performance_monitor import (
    PerformanceSampler,
    format_rate,
    gpu_utilization,
)
from app.ui.base_page import ScrollPage
from app.ui.components.cards import GlassCard
from app.ui.tools.common import Sparkline, hint


class _GpuWorker(QThread):
    value = Signal(object)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._stop = False

    def run(self) -> None:  # pragma: no cover - thread body
        while not self._stop:
            self.value.emit(gpu_utilization())
            for _ in range(30):
                if self._stop:
                    return
                self.msleep(100)

    def stop(self) -> None:
        self._stop = True


class PerformanceTool(ScrollPage):
    title = "Performance"
    subtitle = "Live CPU, memory, network and GPU activity"

    def __init__(self, controller, parent: QWidget | None = None):
        super().__init__(controller, parent)
        self.sampler = PerformanceSampler()
        self._gpu_worker: _GpuWorker | None = None

        grid = QGridLayout()
        grid.setSpacing(14)

        self.cpu_card, self.cpu_value, self.cpu_graph = self._metric(
            "CPU", "Total processor load"
        )
        self.ram_card, self.ram_value, self.ram_graph = self._metric(
            "Memory", "Physical memory in use"
        )
        self.net_card, self.net_value, self.net_graph = self._metric(
            "Network", "Download rate"
        )
        self.gpu_card, self.gpu_value, self.gpu_graph = self._metric(
            "GPU", "3D engine utilisation"
        )

        for index, card in enumerate(
            (self.cpu_card, self.ram_card, self.net_card, self.gpu_card)
        ):
            grid.addWidget(card, index // 2, index % 2)
            grid.setColumnStretch(index % 2, 1)

        self.layout_main.addLayout(grid)
        self.layout_main.addStretch(1)

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._poll)

        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(self._stop_gpu)

    # -- layout ------------------------------------------------------------
    def _metric(self, title: str, subtitle: str) -> tuple[GlassCard, QLabel, Sparkline]:
        card = GlassCard(radius=14)
        card.setMinimumHeight(190)
        from PySide6.QtWidgets import QVBoxLayout

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        heading = QLabel(title)
        heading.setObjectName("CardTitle")
        layout.addWidget(heading)

        value = QLabel("—")
        value.setObjectName("StatValue")
        layout.addWidget(value)

        graph = Sparkline(100, capacity=60)
        graph.setMinimumHeight(64)
        layout.addWidget(graph, 1)

        detail = hint(subtitle)
        layout.addWidget(detail)
        return card, value, graph

    # -- sampling ----------------------------------------------------------
    def _poll(self) -> None:
        data = self.sampler.sample()
        cpu = data.get("cpu", 0.0)
        self.cpu_value.setText(f"{cpu:.0f}%")
        self.cpu_graph.push(cpu)

        ram = data.get("ram", 0.0)
        self.ram_value.setText(f"{ram:.0f}%")
        self.ram_graph.push(ram)
        if data.get("ram_total_gb"):
            self.ram_value.setToolTip(
                f"{data['ram_used_gb']:.1f} GB of {data['ram_total_gb']:.1f} GB"
            )
            self.ram_value.setText(
                f"{ram:.0f}%  ·  {data['ram_used_gb']:.1f} / {data['ram_total_gb']:.1f} GB"
            )

        down = data.get("net_down", 0.0)
        up = data.get("net_up", 0.0)
        self.net_value.setText(format_rate(down))
        self.net_value.setToolTip(f"Upload {format_rate(up)}")
        self.net_graph.set_maximum(max(1.0, 1.6 * max(down, up)))
        self.net_graph.push(down)

    def _on_gpu(self, value) -> None:
        if value is None:
            self.gpu_value.setText("Unavailable")
            return
        self.gpu_value.setText(f"{value:.0f}%")
        self.gpu_graph.push(value)

    # -- lifecycle ---------------------------------------------------------
    def refresh(self) -> None:
        self._poll()

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._poll()
        self._timer.start()
        if self._gpu_worker is None:
            worker = _GpuWorker(self)
            worker.value.connect(self._on_gpu)
            # Stopped workers are dropped on hide; delete them once they exit
            # instead of leaving a thread object per visit behind.
            worker.finished.connect(worker.deleteLater)
            self._gpu_worker = worker
            worker.start()
        elif not self._gpu_worker.isRunning():
            self._gpu_worker.start()

    def hideEvent(self, event):  # noqa: N802
        # Stop polling and let the GPU thread exit on its own: waiting here
        # would block the UI while a PowerShell call finishes.
        self._timer.stop()
        worker = self._gpu_worker
        if worker is not None and worker.isRunning():
            worker.stop()
        self._gpu_worker = None
        super().hideEvent(event)

    def _stop_gpu(self) -> None:
        worker = self._gpu_worker
        if worker is not None and worker.isRunning():
            worker.stop()
            worker.wait(10000)

"""Live CPU, memory, network and GPU sampling without third-party packages.

The Windows APIs are read through ``ctypes``; rates are derived from the delta
between two samples, so the first call returns zeroes.
"""

from __future__ import annotations

import ctypes
import logging
import sys
import time
from ctypes import wintypes

log = logging.getLogger(__name__)


def _available() -> bool:
    return sys.platform == "win32"


class _FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]


class _MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class _MIB_IPSTATS(ctypes.Structure):
    _fields_ = [
        ("dwForwarding", wintypes.DWORD),
        ("dwDefaultTTL", wintypes.DWORD),
        ("dwInReceives", wintypes.DWORD),
        ("dwInHdrErrors", wintypes.DWORD),
        ("dwInAddrErrors", wintypes.DWORD),
        ("dwForwDatagrams", wintypes.DWORD),
        ("dwInUnknownProtos", wintypes.DWORD),
        ("dwInDiscards", wintypes.DWORD),
        ("dwInDelivers", wintypes.DWORD),
        ("dwOutRequests", wintypes.DWORD),
        ("dwRoutingDiscards", wintypes.DWORD),
        ("dwOutDiscards", wintypes.DWORD),
        ("dwOutNoRoutes", wintypes.DWORD),
        ("dwReasmTimeout", wintypes.DWORD),
        ("dwReasmReqds", wintypes.DWORD),
        ("dwReasmOks", wintypes.DWORD),
        ("dwReasmFails", wintypes.DWORD),
        ("dwFragOks", wintypes.DWORD),
        ("dwFragFails", wintypes.DWORD),
        ("dwFragCreates", wintypes.DWORD),
        ("dwNumIf", wintypes.DWORD),
        ("dwNumAddr", wintypes.DWORD),
        ("dwNumRoutes", wintypes.DWORD),
    ]


def _filetime(value: _FILETIME) -> int:
    return (value.dwHighDateTime << 32) | value.dwLowDateTime


def _system_times() -> tuple[int, int] | None:
    if not _available():
        return None
    idle = _FILETIME()
    kernel = _FILETIME()
    user = _FILETIME()
    try:
        if not ctypes.windll.kernel32.GetSystemTimes(
            ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
        ):
            return None
    except Exception:  # pragma: no cover - platform specific
        return None
    # Kernel time already includes the idle time.
    return _filetime(idle), _filetime(kernel) + _filetime(user)


def _memory() -> tuple[int, int]:
    if not _available():
        return 0, 0
    status = _MEMORYSTATUSEX()
    status.dwLength = ctypes.sizeof(status)
    try:
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return 0, 0
    except Exception:  # pragma: no cover - platform specific
        return 0, 0
    return int(status.ullTotalPhys), int(status.ullTotalPhys - status.ullAvailPhys)


def _network() -> tuple[int, int] | None:
    if not _available():
        return None
    stats = _MIB_IPSTATS()
    try:
        # AF_INET = 2
        result = ctypes.windll.iphlpapi.GetIpStatisticsEx(ctypes.byref(stats), 2)
    except Exception:  # pragma: no cover - platform specific
        return None
    if result != 0:
        return None
    return int(stats.dwInReceives), int(stats.dwOutRequests)


class PerformanceSampler:
    """Turns cumulative Windows counters into per-second rates."""

    def __init__(self) -> None:
        self._prev_cpu: tuple[int, int] | None = None
        self._prev_net: tuple[int, int] | None = None
        self._prev_time: float | None = None

    def sample(self) -> dict:
        now = time.monotonic()
        elapsed = (now - self._prev_time) if self._prev_time else 0.0
        self._prev_time = now

        cpu = 0.0
        times = _system_times()
        if times is not None:
            idle, total = times
            if self._prev_cpu is not None:
                idle_delta = idle - self._prev_cpu[0]
                total_delta = total - self._prev_cpu[1]
                if total_delta > 0:
                    cpu = max(0.0, min(100.0, (1.0 - idle_delta / total_delta) * 100.0))
            self._prev_cpu = (idle, total)

        total_ram, used_ram = _memory()
        ram_percent = (used_ram / total_ram * 100.0) if total_ram else 0.0

        down = up = 0.0
        net = _network()
        if net is not None:
            if self._prev_net is not None and elapsed > 0:
                in_delta = net[0] - self._prev_net[0]
                out_delta = net[1] - self._prev_net[1]
                # Counters wrap at 2^32 on some adapters.
                if in_delta >= 0:
                    down = in_delta / elapsed
                if out_delta >= 0:
                    up = out_delta / elapsed
            self._prev_net = net

        return {
            "cpu": cpu,
            "ram": ram_percent,
            "ram_used_gb": used_ram / (1024**3),
            "ram_total_gb": total_ram / (1024**3),
            "net_down": down,
            "net_up": up,
            "supported": _available(),
        }


def gpu_utilization() -> float | None:
    """Total 3D engine utilisation, or ``None`` when the counters are missing.

    The GPU performance counters are English-named, so a localised Windows
    build without the English counter set simply reports "unavailable".
    """
    if not _available():
        return None
    from app.services.tools_platform import powershell

    script = (
        "$samples = (Get-Counter '\\GPU Engine(*engtype_3D)\\Utilization Percentage' "
        "-ErrorAction SilentlyContinue).CounterSamples; "
        "if ($samples) { ($samples | Measure-Object -Property CookedValue -Sum).Sum } else { -1 }"
    )
    ok, output = powershell(script, timeout=8)
    if not ok:
        return None
    for token in output.split():
        try:
            value = float(token.replace(",", "."))
        except ValueError:
            continue
        if value < 0:
            return None
        return max(0.0, min(100.0, value))
    return None


def format_rate(bytes_per_second: float) -> str:
    """``1.24 MB/s`` style label."""
    value = float(bytes_per_second)
    for unit in ("B/s", "KB/s", "MB/s", "GB/s"):
        if value < 1024 or unit == "GB/s":
            return f"{value:.0f} {unit}" if unit == "B/s" else f"{value:.2f} {unit}"
        value /= 1024
    return f"{value:.2f} GB/s"

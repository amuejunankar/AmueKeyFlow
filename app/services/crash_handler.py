"""Last-resort crash reporting and the diagnostics bundle.

The windowed build has no console, so an unhandled exception used to end the
process with nothing but whatever had already been flushed to ``keyflow.log``.
Installing this module writes a readable report next to that log for both a
Python exception escaping any thread and a hard fault (segfault, abort) caught
by :mod:`faulthandler`.

Everything here is deliberately defensive: a failure while reporting a crash
must never raise out of the hook and hide the original error.
"""

from __future__ import annotations

import datetime as _datetime
import faulthandler
import logging
import os
import platform
import sys
import threading
import traceback
from pathlib import Path

from app.constants import APP_NAME, APP_VERSION, DATA_DIR, DB_PATH, IS_FROZEN, LOG_DIR

log = logging.getLogger(__name__)

#: Number of crash reports kept; older ones are deleted when a new one is written.
CRASH_KEEP = 10

#: Standalone faulthandler output (hard faults), appended to across runs.
FAULT_FILE_NAME = "faults.log"

#: Lines of ``keyflow.log`` included in a copied diagnostics bundle.
LOG_TAIL_LINES = 40

_state: dict[str, object] = {
    "installed": False,
    "log_dir": None,
    "fault_file": None,
    "previous_excepthook": None,
    "previous_thread_hook": None,
}


def _timestamp() -> str:
    return _datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _folder(log_dir: Path | str | None) -> Path:
    return Path(log_dir) if log_dir is not None else LOG_DIR


def crash_report_path(when: _datetime.datetime | None = None, *, log_dir=None) -> Path:
    """Return an unused ``crash-<stamp>-<pid>.log`` path inside the log folder."""
    folder = _folder(log_dir)
    stamp = (when or _datetime.datetime.now()).strftime("%Y%m%d-%H%M%S")
    path = folder / f"crash-{stamp}-{os.getpid()}.log"
    counter = 1
    while path.exists():
        path = folder / f"crash-{stamp}-{os.getpid()}-{counter}.log"
        counter += 1
    return path


def format_report(
    exc_type,
    exc_value,
    exc_tb,
    *,
    context: str = "Unhandled exception",
    thread_name: str | None = None,
) -> str:
    """Render a crash report: environment header plus the formatted traceback."""
    header = [
        "=" * 78,
        f"{APP_NAME} {APP_VERSION} crash report",
        "=" * 78,
        f"Time:       {_timestamp()}",
        f"Context:    {context}",
        f"Thread:     {thread_name or threading.current_thread().name}",
        f"Python:     {platform.python_version()} ({platform.python_implementation()})",
        f"Platform:   {platform.platform()}",
        f"Frozen:     {'yes' if IS_FROZEN else 'no'}",
        f"Executable: {sys.executable}",
        f"Data dir:   {DATA_DIR}",
        "",
        f"--- {context} ---",
    ]
    body = "".join(traceback.format_exception(exc_type, exc_value, exc_tb)).rstrip()
    return "\n".join(header) + "\n" + body + "\n"


def _prune_reports(folder: Path, keep: int = CRASH_KEEP) -> None:
    """Keep the newest ``keep`` reports; report names start with a timestamp."""
    try:
        reports = sorted(folder.glob("crash-*.log"), key=lambda path: path.name, reverse=True)
        for stale in reports[keep:]:
            stale.unlink(missing_ok=True)
    except OSError:
        log.debug("Could not prune old crash reports", exc_info=True)


def write_crash_report(
    exc_type,
    exc_value,
    exc_tb,
    *,
    context: str = "Unhandled exception",
    thread_name: str | None = None,
    log_dir=None,
) -> Path | None:
    """Write a crash report and return its path, or ``None`` if that failed."""
    folder = _folder(log_dir)
    try:
        folder.mkdir(parents=True, exist_ok=True)
        path = crash_report_path(log_dir=folder)
        path.write_text(
            format_report(exc_type, exc_value, exc_tb, context=context, thread_name=thread_name),
            encoding="utf-8",
            errors="replace",
        )
        _prune_reports(folder)
        log.critical("%s — crash report written to %s", context, path)
        return path
    except Exception:
        log.exception("Could not write a crash report")
        return None


def _print_to_stderr(exc_type, exc_value, exc_tb) -> None:
    """Print like the default hook, but only when a stderr stream exists.

    A windowed PyInstaller build leaves ``sys.stderr`` as ``None``; printing
    there would raise inside the crash hook.
    """
    if sys.stderr is None:
        return
    try:
        traceback.print_exception(exc_type, exc_value, exc_tb)
    except Exception:
        pass


def _handle_exception(exc_type, exc_value, exc_tb) -> None:
    write_crash_report(
        exc_type,
        exc_value,
        exc_tb,
        context="Unhandled exception",
        log_dir=_state.get("log_dir"),
    )
    _print_to_stderr(exc_type, exc_value, exc_tb)


def _handle_thread_exception(args) -> None:
    thread = getattr(args, "thread", None)
    write_crash_report(
        args.exc_type,
        args.exc_value,
        args.exc_traceback,
        context="Unhandled exception in a worker thread",
        thread_name=getattr(thread, "name", None),
        log_dir=_state.get("log_dir"),
    )
    previous = _state.get("previous_thread_hook")
    if callable(previous):
        try:
            previous(args)
        except Exception:
            pass


def install_crash_handler(log_dir=None) -> Path | None:
    """Enable faulthandler and both exception hooks. Safe to call twice.

    Returns the fault log path. Reports go to ``log_dir`` (the folder holding
    ``keyflow.log`` by default).
    """
    folder = _folder(log_dir)
    if _state["installed"]:
        return folder / FAULT_FILE_NAME
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        log.exception("Crash reporting could not create %s", folder)
    _state["log_dir"] = folder

    try:
        # Unbuffered binary append: faulthandler writes straight to the fd, so a
        # hard fault still leaves the traceback on disk.
        fault_file = open(folder / FAULT_FILE_NAME, "ab", buffering=0)
        fault_file.write(
            (
                f"\n--- {APP_NAME} {APP_VERSION} started {_timestamp()} "
                f"(pid {os.getpid()}) ---\n"
            ).encode("utf-8", "replace")
        )
        faulthandler.enable(file=fault_file, all_threads=True)
        _state["fault_file"] = fault_file
    except Exception:
        log.exception("faulthandler could not be enabled")

    _state["previous_excepthook"] = sys.excepthook
    _state["previous_thread_hook"] = getattr(threading, "excepthook", None)
    sys.excepthook = _handle_exception
    threading.excepthook = _handle_thread_exception
    _state["installed"] = True
    return folder / FAULT_FILE_NAME


def _read_log_tail(folder: Path, count: int) -> list[str]:
    path = folder / "keyflow.log"
    try:
        with path.open("rb") as handle:
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            handle.seek(max(0, size - 65_536))
            data = handle.read()
    except OSError:
        return ["(no log file yet)"]
    text = data.decode("utf-8", "replace")
    rows = text.splitlines()
    if size > 65_536 and rows:
        rows = rows[1:]  # the window may start mid-line
    return rows[-max(1, count):] or ["(log is empty)"]


def _attr(obj, name: str, default=None):
    try:
        return getattr(obj, name, default)
    except Exception:
        return default


def _describe(call, label: str, lines: list[str]) -> None:
    try:
        lines.append(f"{label:24} {call()}")
    except Exception as exc:  # a broken service must not break diagnostics
        lines.append(f"{label:24} unavailable ({exc.__class__.__name__})")


def collect_diagnostics(
    controller=None,
    *,
    log_tail_lines: int = LOG_TAIL_LINES,
    log_dir=None,
) -> str:
    """Build the text placed on the clipboard by Settings → Copy diagnostics.

    It contains no secrets: version and environment, the engine state, the
    active profile's counts and the tail of the log.
    """
    folder = _folder(log_dir)
    lines = [
        f"{APP_NAME} {APP_VERSION} diagnostics",
        f"Generated {_timestamp()}",
        "",
        "[environment]",
        f"{'Python':24} {platform.python_version()} ({platform.python_implementation()})",
        f"{'Platform':24} {platform.platform()}",
        f"{'Frozen build':24} {'yes' if IS_FROZEN else 'no'}",
        f"{'Executable':24} {sys.executable}",
        f"{'Data directory':24} {DATA_DIR}",
        f"{'Log directory':24} {folder}",
    ]
    try:
        kb = DB_PATH.stat().st_size / 1024
        lines.append(f"{'Database':24} {kb:.0f} KB")
    except OSError:
        lines.append(f"{'Database':24} missing")

    reports = sorted(folder.glob("crash-*.log"))
    latest = f" (latest {reports[-1].name})" if reports else ""
    lines.append(f"{'Crash reports':24} {len(reports)}{latest}")

    if controller is not None:
        lines += ["", "[settings]"]
        settings = _attr(controller, "settings")
        for key in (
            "theme",
            "accent",
            "logging_level",
            "debug_mode",
            "engine_enabled",
            "mappings_enabled",
            "start_with_windows",
            "minimize_to_tray",
        ):
            if settings is None:
                lines.append(f"{key:24} unavailable")
            else:
                _describe(lambda key=key: settings.get(key), key, lines)

        lines += ["", "[state]"]
        engine = _attr(controller, "engine")
        if engine is not None:
            try:
                status = engine.status()
            except Exception:
                status = {}
            for key in ("running", "enabled", "paused", "emergency"):
                lines.append(f"{'engine.' + key:24} {status.get(key, 'unavailable')}")
        _describe(
            lambda: getattr(controller.profiles.active, "name", "?"),
            "active profile",
            lines,
        )
        _describe(lambda: len(controller.profiles.active_mappings()), "mappings", lines)
        _describe(lambda: len(controller.db.list_app_overrides()), "app overrides", lines)

    lines += ["", f"[log tail — last {log_tail_lines} lines]"]
    lines.extend(_read_log_tail(folder, log_tail_lines))
    return "\n".join(lines) + "\n"

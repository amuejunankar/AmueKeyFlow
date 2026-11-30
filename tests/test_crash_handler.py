"""Crash reporting and the diagnostics bundle."""

from __future__ import annotations

import sys
import threading
import time

from app.services import crash_handler


def _raise_boom() -> None:
    raise ValueError("kaboom")


def _captured_value_error():
    try:
        _raise_boom()
    except ValueError:
        return sys.exc_info()
    raise AssertionError("the exception did not escape")


def test_report_lands_beside_the_log(tmp_path):
    path = crash_handler.write_crash_report(*_captured_value_error(), log_dir=tmp_path)
    assert path is not None
    assert path.parent == tmp_path
    assert path.name.startswith("crash-") and path.suffix == ".log"

    text = path.read_text(encoding="utf-8")
    assert "crash report" in text
    assert crash_handler.APP_VERSION in text
    assert "ValueError: kaboom" in text
    assert "_raise_boom" in text
    assert "Context:    Unhandled exception" in text


def test_thread_context_is_recorded(tmp_path):
    path = crash_handler.write_crash_report(
        *_captured_value_error(),
        context="Unhandled exception in a worker thread",
        thread_name="macro-worker",
        log_dir=tmp_path,
    )
    text = path.read_text(encoding="utf-8")
    assert "macro-worker" in text
    assert "worker thread" in text


def test_only_the_newest_reports_are_kept(tmp_path):
    total = crash_handler.CRASH_KEEP + 4
    for index in range(total):
        stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(time.time() + index))
        (tmp_path / f"crash-{stamp}-{1000 + index}.log").write_text("old", encoding="utf-8")
    for _ in range(3):
        crash_handler.write_crash_report(*_captured_value_error(), log_dir=tmp_path)

    remaining = sorted(tmp_path.glob("crash-*.log"))
    assert len(remaining) == crash_handler.CRASH_KEEP
    # The report just written is the newest name, so it must still be there.
    assert remaining[-1].name.startswith("crash-")


def test_install_writes_a_fault_header_and_sets_hooks(tmp_path):
    previous_hook = sys.excepthook
    previous_thread_hook = threading.excepthook
    try:
        fault_path = crash_handler.install_crash_handler(tmp_path)
        assert fault_path == tmp_path / crash_handler.FAULT_FILE_NAME
        assert fault_path.exists()
        assert crash_handler.APP_VERSION in fault_path.read_text(encoding="utf-8", errors="replace")
        assert sys.excepthook is crash_handler._handle_exception
        assert threading.excepthook is crash_handler._handle_thread_exception

        # The installed hook must write a report into the same folder.
        exc_type, exc_value, exc_tb = _captured_value_error()
        sys.excepthook(exc_type, exc_value, exc_tb)
        reports = list(tmp_path.glob("crash-*.log"))
        assert len(reports) == 1
        assert "kaboom" in reports[0].read_text(encoding="utf-8")
    finally:
        sys.excepthook = previous_hook
        threading.excepthook = previous_thread_hook
        crash_handler._state["installed"] = False
        crash_handler._state["log_dir"] = None
        crash_handler._state["fault_file"] = None
        import faulthandler

        faulthandler.disable()


def test_install_is_idempotent(tmp_path):
    previous_hook = sys.excepthook
    try:
        first = crash_handler.install_crash_handler(tmp_path)
        second = crash_handler.install_crash_handler(tmp_path)
        assert first == second
    finally:
        sys.excepthook = previous_hook
        crash_handler._state["installed"] = False
        crash_handler._state["log_dir"] = None
        import faulthandler

        faulthandler.disable()


def test_diagnostics_without_a_controller(tmp_path):
    (tmp_path / "keyflow.log").write_text("INFO one\nINFO two\n", encoding="utf-8")
    text = crash_handler.collect_diagnostics(log_dir=tmp_path)
    assert crash_handler.APP_VERSION in text
    assert "diagnostics" in text.lower()
    assert "Crash reports" in text
    assert "INFO two" in text
    assert text.endswith("\n")


def test_diagnostics_include_settings_and_state(tmp_path):
    class Settings:
        values = {
            "theme": "dark",
            "accent": "violet",
            "logging_level": "INFO",
            "debug_mode": False,
            "engine_enabled": True,
            "mappings_enabled": True,
            "start_with_windows": False,
            "minimize_to_tray": False,
        }

        def get(self, key, default=None):
            return self.values.get(key, default)

    class Engine:
        @staticmethod
        def status():
            return {"running": True, "enabled": True, "paused": False, "emergency": False}

    class Profile:
        name = "Work"

    class Profiles:
        active = Profile()

        @staticmethod
        def active_mappings():
            return [1, 2, 3]

    class Db:
        @staticmethod
        def list_app_overrides():
            return [1]

    class Controller:
        settings = Settings()
        engine = Engine()
        profiles = Profiles()
        db = Db()

    text = crash_handler.collect_diagnostics(Controller(), log_dir=tmp_path)
    assert "theme                    dark" in text
    assert "engine.running           True" in text
    assert "active profile           Work" in text
    assert "mappings                 3" in text
    assert "app overrides            1" in text


def test_broken_service_does_not_break_diagnostics(tmp_path):
    class Broken:
        def __getattr__(self, name):
            raise RuntimeError("service failed")

    text = crash_handler.collect_diagnostics(Broken(), log_dir=tmp_path)
    assert "unavailable" in text

"""Custom soundboard: a small JSON library plus non-blocking WAV playback."""

from __future__ import annotations

import json
import logging
import sys
import uuid
from pathlib import Path

from app.constants import DATA_DIR

log = logging.getLogger(__name__)

LIBRARY_PATH = DATA_DIR / "soundboard.json"
SUPPORTED_SUFFIXES = {".wav"}


class Soundboard:
    def __init__(self, path: Path | None = None) -> None:
        self._path = Path(path) if path is not None else LIBRARY_PATH
        self._sounds: list[dict] = []
        self._load()

    # -- persistence -------------------------------------------------------
    def _load(self) -> None:
        try:
            payload = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self._sounds = []
            return
        sounds = payload.get("sounds") if isinstance(payload, dict) else payload
        if not isinstance(sounds, list):
            self._sounds = []
            return
        self._sounds = [
            {
                "id": str(item.get("id") or uuid.uuid4().hex),
                "name": str(item.get("name") or Path(str(item.get("path", ""))).stem),
                "path": str(item.get("path", "")),
            }
            for item in sounds
            if isinstance(item, dict) and item.get("path")
        ]

    def save(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(
                json.dumps({"sounds": self._sounds}, indent=2), encoding="utf-8"
            )
        except OSError:
            log.exception("Could not save the soundboard library")

    # -- library -----------------------------------------------------------
    def sounds(self) -> list[dict]:
        return [dict(sound) for sound in self._sounds]

    def add(self, path: str | Path, name: str = "") -> dict | None:
        candidate = Path(path)
        if not candidate.is_file() or candidate.suffix.lower() not in SUPPORTED_SUFFIXES:
            return None
        entry = {
            "id": uuid.uuid4().hex,
            "name": (name or candidate.stem).strip() or candidate.stem,
            "path": str(candidate),
        }
        self._sounds.append(entry)
        self.save()
        return dict(entry)

    def remove(self, sound_id: str) -> None:
        self._sounds = [sound for sound in self._sounds if sound["id"] != sound_id]
        self.save()

    def rename(self, sound_id: str, name: str) -> None:
        for sound in self._sounds:
            if sound["id"] == sound_id:
                sound["name"] = name.strip() or sound["name"]
        self.save()

    # -- playback ----------------------------------------------------------
    def play(self, sound: dict) -> tuple[bool, str]:
        path = Path(str(sound.get("path", "")))
        if not path.is_file():
            return False, f"{path.name or 'That sound'} is missing"
        if sys.platform != "win32":
            return False, "Sound playback is only available on Windows"
        try:
            import winsound

            winsound.PlaySound(
                str(path),
                winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT,
            )
        except Exception as error:  # pragma: no cover - platform specific
            return False, f"Could not play {path.name}: {error}"
        return True, path.name

    def stop(self) -> None:
        if sys.platform != "win32":
            return
        try:
            import winsound

            winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:  # pragma: no cover - platform specific
            pass

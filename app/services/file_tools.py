"""Filesystem scanners behind the disk tools.

Both scanners are plain functions so they can run on a worker thread and be
tested without Qt.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Callable, Iterable

#: Directories never worth walking into.
SKIP_NAMES = {
    "$recycle.bin",
    "system volume information",
    "windows",
    "winsxs",
    "node_modules",
    ".git",
    ".svn",
    "__pycache__",
    ".venv",
}


def _is_candidate(path: Path) -> bool:
    return path.name.lower() not in SKIP_NAMES


def find_empty_dirs(
    root: str | Path,
    max_depth: int = 60,
    cancel: Callable[[], bool] | None = None,
) -> list[Path]:
    """Directories below ``root`` that contain no files anywhere inside them."""
    base = Path(root)
    if not base.is_dir():
        return []
    empties: list[Path] = []

    def walk(directory: Path, depth: int) -> bool:
        if cancel is not None and cancel():
            return False
        try:
            entries = list(os.scandir(directory))
        except OSError:
            # An unreadable directory is not empty; never delete its parent.
            return False
        empty = True
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    child = Path(entry.path)
                    if depth < max_depth and _is_candidate(child) and walk(child, depth + 1):
                        empties.append(child)
                    else:
                        empty = False
                else:
                    empty = False
            except OSError:
                empty = False
        return empty

    walk(base, 0)
    return empties


def delete_paths(paths: Iterable[Path], cancel: Callable[[], bool] | None = None) -> tuple[int, list[str]]:
    """Remove directories, deepest first, returning ``(removed, errors)``."""
    removed = 0
    errors: list[str] = []
    ordered = sorted({Path(path) for path in paths}, key=lambda item: len(item.parts), reverse=True)
    for path in ordered:
        if cancel is not None and cancel():
            break
        try:
            path.rmdir()
            removed += 1
        except FileNotFoundError:
            continue
        except OSError as error:
            errors.append(f"{path}: {error.strerror or error}")
    return removed, errors


def _head_digest(path: Path, length: int = 65536) -> str | None:
    try:
        with path.open("rb") as handle:
            return hashlib.sha256(handle.read(length)).hexdigest()
    except OSError:
        return None


def file_digest(path: Path, cancel: Callable[[], bool] | None = None) -> str | None:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            while True:
                if cancel is not None and cancel():
                    return None
                chunk = handle.read(1 << 20)
                if not chunk:
                    break
                digest.update(chunk)
    except OSError:
        return None
    return digest.hexdigest()


def find_duplicates(
    root: str | Path,
    min_size: int = 1,
    cancel: Callable[[], bool] | None = None,
    progress: Callable[[int, int], None] | None = None,
) -> list[dict]:
    """Groups of byte-identical files, largest waste first.

    Each group is ``{"size": int, "digest": str, "paths": [Path, ...]}``.
    Files are grouped by size first, then by the hash of their first 64 KiB, and
    only survivors are hashed completely.
    """
    base = Path(root)
    if not base.is_dir():
        return []

    by_size: dict[int, list[Path]] = {}
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(base):
        if cancel is not None and cancel():
            return []
        dirnames[:] = [name for name in dirnames if name.lower() not in SKIP_NAMES]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                size = path.stat().st_size
            except OSError:
                continue
            scanned += 1
            if progress is not None and scanned % 250 == 0:
                progress(scanned, 0)
            if size < min_size:
                continue
            by_size.setdefault(size, []).append(path)

    groups: list[dict] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_head: dict[str, list[Path]] = {}
        for path in paths:
            head = _head_digest(path)
            if head is not None:
                by_head.setdefault(head, []).append(path)
        for candidates in by_head.values():
            if len(candidates) < 2:
                continue
            by_full: dict[str, list[Path]] = {}
            for path in candidates:
                digest = file_digest(path, cancel)
                if digest is not None:
                    by_full.setdefault(digest, []).append(path)
            for digest, final in by_full.items():
                if len(final) > 1:
                    groups.append(
                        {
                            "size": size,
                            "digest": digest,
                            "paths": sorted(final, key=lambda item: str(item).lower()),
                        }
                    )
    groups.sort(key=lambda group: group["size"] * (len(group["paths"]) - 1), reverse=True)
    return groups


def delete_duplicates(paths: Iterable[Path]) -> tuple[int, int, list[str]]:
    """Delete files, returning ``(removed, bytes_freed, errors)``."""
    removed = 0
    freed = 0
    errors: list[str] = []
    for path in paths:
        try:
            size = path.stat().st_size
            path.unlink()
        except FileNotFoundError:
            continue
        except OSError as error:
            errors.append(f"{path}: {error.strerror or error}")
            continue
        removed += 1
        freed += size
    return removed, freed, errors


def human_size(value: float) -> str:
    units = ("B", "KB", "MB", "GB", "TB")
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

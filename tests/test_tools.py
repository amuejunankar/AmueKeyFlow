"""Tests for the Tools hub services: QR encoding, scanners and helpers."""

from __future__ import annotations

import json

import pytest

from app.services import qr_code
from app.services.file_tools import (
    delete_duplicates,
    delete_paths,
    find_duplicates,
    find_empty_dirs,
    human_size,
)
from app.services.performance_monitor import PerformanceSampler, format_rate
from app.services.soundboard import Soundboard
from app.services.tools_platform import wifi_qr_payload


# -- QR ---------------------------------------------------------------------
def test_reed_solomon_remainder_is_divisible():
    data = [0x40, 0x14, 0x10, 0x20, 0x30, 0x40]
    ec = qr_code.reed_solomon(data, 10)
    assert len(ec) == 10
    polynomial = data + ec
    for index in range(10):
        x = qr_code._EXP[index]
        accumulator = 0
        for coefficient in polynomial:
            accumulator = qr_code._mul(accumulator, x) ^ coefficient
        assert accumulator == 0


def test_format_bits_round_trip():
    for mask in range(8):
        bits = qr_code._format_bits(mask)
        assert bits < (1 << 15)
        # Error level M is 00, so the upper five bits are just the mask.
        assert (bits ^ qr_code._FORMAT_MASK) >> 10 == mask


def test_matrix_has_function_patterns():
    matrix = qr_code.encode("WIFI:T:WPA;S:Test;P:secret;;")
    size = len(matrix)
    assert (size - 17) % 4 == 0
    assert 1 <= (size - 17) // 4 <= 10

    for row in range(7):
        for col in range(7):
            expected = row in (0, 6) or col in (0, 6) or (2 <= row <= 4 and 2 <= col <= 4)
            assert matrix[row][col] is expected
    for index in range(8, size - 8):
        assert matrix[6][index] == (index % 2 == 0)
        assert matrix[index][6] == (index % 2 == 0)
    # Dark module.
    assert matrix[size - 8][8] is True


def test_qr_rejects_oversized_payload():
    with pytest.raises(ValueError):
        qr_code.encode("x" * 4000)


def test_wifi_payload_escaping():
    payload = wifi_qr_payload("My;Net", "p:a,s\\s")
    assert payload.startswith("WIFI:T:WPA;S:My\\;Net;")
    assert "P:p\\:a\\,s\\\\s" in payload
    assert wifi_qr_payload("Open", "") == "WIFI:T:nopass;S:Open;;"
    assert wifi_qr_payload("") == ""


# -- scanners ---------------------------------------------------------------
def test_find_and_delete_empty_dirs(tmp_path):
    deep = tmp_path / "a" / "b" / "c"
    deep.mkdir(parents=True)
    keep = tmp_path / "keep"
    keep.mkdir()
    (keep / "file.txt").write_text("data", encoding="utf-8")

    found = find_empty_dirs(tmp_path)
    assert {path.name for path in found} == {"a", "b", "c"}

    removed, errors = delete_paths(found)
    assert errors == []
    assert removed == 3
    assert not (tmp_path / "a").exists()
    assert (tmp_path / "keep").exists()


def test_find_and_delete_duplicates(tmp_path):
    payload = b"duplicate payload" * 500
    (tmp_path / "one.bin").write_bytes(payload)
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "two.bin").write_bytes(payload)
    (tmp_path / "unique.bin").write_bytes(b"something else entirely")

    groups = find_duplicates(tmp_path, min_size=1)
    assert len(groups) == 1
    assert len(groups[0]["paths"]) == 2
    assert groups[0]["size"] == len(payload)

    extras = groups[0]["paths"][1:]
    removed, freed, errors = delete_duplicates(extras)
    assert (removed, freed, errors) == (1, len(payload), [])
    assert (tmp_path / "one.bin").exists()
    assert not (sub / "two.bin").exists()


def test_human_size():
    assert human_size(512) == "512 B"
    assert human_size(2048) == "2.0 KB"
    assert human_size(5 * 1024**2) == "5.0 MB"


# -- soundboard -------------------------------------------------------------
def test_soundboard_add_and_remove(tmp_path):
    library = tmp_path / "soundboard.json"
    first = tmp_path / "applause.wav"
    first.write_bytes(b"RIFF")
    second = tmp_path / "drum.wav"
    second.write_bytes(b"RIFF")
    notes = tmp_path / "notes.txt"
    notes.write_text("no", encoding="utf-8")

    board = Soundboard(library)
    assert board.sounds() == []

    entry = board.add(first)
    assert entry is not None and entry["name"] == "applause"
    assert board.add(notes) is None  # unsupported suffix
    board.add(second, "Drum hit")

    reloaded = Soundboard(library)
    assert [sound["name"] for sound in reloaded.sounds()] == ["applause", "Drum hit"]
    stored = json.loads(library.read_text(encoding="utf-8"))
    assert len(stored["sounds"]) == 2

    reloaded.remove(entry["id"])
    assert [sound["name"] for sound in reloaded.sounds()] == ["Drum hit"]


# -- performance ------------------------------------------------------------
def test_sampler_returns_known_keys():
    sampler = PerformanceSampler()
    first = sampler.sample()
    second = sampler.sample()
    for sample in (first, second):
        assert set(sample) >= {"cpu", "ram", "net_down", "net_up", "ram_total_gb"}
        assert 0.0 <= sample["cpu"] <= 100.0
        assert 0.0 <= sample["ram"] <= 100.0
    assert format_rate(0) == "0 B/s"
    assert format_rate(2048) == "2.00 KB/s"

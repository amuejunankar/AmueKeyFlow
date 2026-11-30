"""Tests for the dashboard counters and the delete/undo path."""

from datetime import datetime, timedelta, timezone

from app.database.database import Database
from app.database.models import Mapping


def _mapping(profile_id: str, name: str = "Caps to copy") -> Mapping:
    return Mapping(
        id="mapping-1",
        name=name,
        input_config={"key": "caps_lock"},
        output_config={"mods": ["ctrl"], "key": "c"},
        mapping_type="shortcut",
        profile_id=profile_id,
    )


def _database(tmp_path) -> Database:
    db = Database(path=tmp_path / "keyflow.db", backup_dir=tmp_path / "backups")
    db.connect()
    return db


def test_count_activity_since_counts_only_newer_rows(tmp_path):
    db = _database(tmp_path)
    profile = db.create_profile("Work")
    mapping = _mapping(profile.id)
    db.save_mapping(mapping)
    db.add_activity(mapping, "CAPS LOCK", "CTRL+C")
    db.add_activity(mapping, "CAPS LOCK", "CTRL+C")

    future = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat(timespec="seconds")
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(timespec="seconds")

    assert db.count_activity_since(past) == 2
    assert db.count_activity_since(future) == 0
    db.close()


def test_deleted_mapping_can_be_restored_with_its_id(tmp_path):
    db = _database(tmp_path)
    profile = db.create_profile("Work")
    mapping = _mapping(profile.id)
    db.save_mapping(mapping)

    db.delete_mapping(mapping.id)
    assert db.get_mapping(mapping.id) is None

    db.save_mapping(mapping)
    restored = db.get_mapping(mapping.id)
    assert restored is not None
    assert restored.id == mapping.id
    assert restored.profile_id == profile.id
    assert restored.name == "Caps to copy"
    assert restored.is_enabled is True
    assert db.count_mappings() == (1, 1)
    db.close()

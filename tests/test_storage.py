import pytest

from media_library.catalog import Catalog
from media_library.models.media_file import AudioFile
from media_library.models.tag import Tag
from media_library.storage.json_storage import JsonStorage


def test_save_and_load_roundtrip(tmp_path):
    storage = JsonStorage(str(tmp_path / "catalog.json"))
    catalog = Catalog()
    a = AudioFile(str(tmp_path / "song.mp3"), "Artist", "Album", 120.0)
    a.add_tag(Tag("rock"))
    catalog.add(a)

    storage.save(catalog)
    loaded = storage.load()

    assert len(loaded) == 1
    item = loaded.all()[0]
    assert item.name == "song.mp3"
    assert Tag("rock") in item.tags


def test_load_missing_file_returns_empty(tmp_path):
    storage = JsonStorage(str(tmp_path / "missing.json"))
    assert len(storage.load()) == 0

import pytest

from media_library.catalog import Catalog
from media_library.exceptions import DuplicateMediaError, MediaNotFoundError
from media_library.models.media_file import AudioFile, VideoFile
from media_library.models.tag import Tag


@pytest.fixture
def catalog(tmp_path):
    c = Catalog()
    a1 = AudioFile(str(tmp_path / "a1.mp3"), "Artist1", "Album1", 100.0)
    a2 = AudioFile(str(tmp_path / "a2.mp3"), "Artist1", "Album2", 200.0)
    v1 = VideoFile(str(tmp_path / "v1.mp4"), "1080p", 3600.0)
    c.add(a1)
    c.add(a2)
    c.add(v1)
    return c


def test_add_duplicate_raises(catalog, tmp_path):
    dup = AudioFile(str(tmp_path / "a1.mp3"), "X", "Y", 1.0)
    with pytest.raises(DuplicateMediaError):
        catalog.add(dup)


def test_remove_missing_raises(catalog):
    with pytest.raises(MediaNotFoundError):
        catalog.remove("nope.mp3")


def test_search(catalog):
    assert len(catalog.search("a1")) == 1


def test_filter_by_type(catalog):
    assert len(catalog.filter_by_type("audio")) == 2
    assert len(catalog.filter_by_type("video")) == 1


def test_filter_by_artist(catalog):
    assert len(catalog.filter_by_artist("Artist1")) == 2


def test_filter_by_tag(catalog):
    tag = Tag("fav")
    catalog.add_tag(catalog.all()[0].file_path, tag)
    assert len(catalog.filter_by_tag(tag)) == 1


def test_stats(catalog):
    s = catalog.stats()
    assert s["total"] == 3
    assert s["audio"] == 2
    assert s["video"] == 1

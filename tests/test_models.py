import pytest

from media_library.models.media_file import AudioFile, VideoFile
from media_library.models.tag import Tag


def test_tag_normalization():
    t = Tag("  Rock  ")
    assert t.name == "rock"


def test_tag_empty_raises():
    with pytest.raises(ValueError):
        Tag("   ")


def test_tag_equality_and_hash():
    assert Tag("Rock") == Tag("rock")
    assert hash(Tag("Rock")) == hash(Tag("rock"))


def test_audio_file_type(tmp_path):
    f = tmp_path / "song.mp3"
    f.write_bytes(b"x" * 100)
    a = AudioFile(str(f), artist="A", album="B", duration_seconds=120.0)
    assert a.get_media_type() == "Audio"
    assert a.size == 100


def test_video_file_type(tmp_path):
    f = tmp_path / "movie.mp4"
    f.write_bytes(b"x" * 50)
    v = VideoFile(str(f), resolution="1080p", duration_seconds=3600.0)
    assert v.get_media_type() == "Video"


def test_add_remove_tag(tmp_path):
    f = tmp_path / "song.mp3"
    a = AudioFile(str(f), artist="A", album="B", duration_seconds=10.0)
    tag = Tag("favorite")
    a.add_tag(tag)
    assert tag in a.tags
    a.remove_tag(tag)
    assert tag not in a.tags

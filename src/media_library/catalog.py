# ------ Catalog: manages the collection of MediaFile objects ------

from pathlib import Path

from media_library.exceptions import (
    DuplicateMediaError,
    MediaNotFoundError,
)
from media_library.models.media_file import AudioFile, MediaFile, VideoFile
from media_library.models.tag import Tag


class Catalog:
    """In-memory catalog of media files with search/filter capabilities."""

    def __init__(self) -> None:
        # key = resolved absolute path string, value = MediaFile
        self._items: dict[str, MediaFile] = {}

    # ---------- CRUD ----------

    def add(self, media: MediaFile) -> None:
        key = str(media.file_path.resolve())
        if key in self._items:
            raise DuplicateMediaError(f"Media already in catalog: {media.file_path}")
        self._items[key] = media

    def remove(self, file_path: str) -> MediaFile:
        key = str(Path(file_path).resolve())
        if key not in self._items:
            raise MediaNotFoundError(f"Media not found: {file_path}")
        return self._items.pop(key)

    def get(self, file_path: str) -> MediaFile:
        key = str(Path(file_path).resolve())
        if key not in self._items:
            raise MediaNotFoundError(f"Media not found: {file_path}")
        return self._items[key]

    def all(self) -> list[MediaFile]:
        return list(self._items.values())

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, file_path: str) -> bool:
        return str(Path(file_path).resolve()) in self._items

    # ---------- Search & Filter ----------

    def search(self, query: str) -> list[MediaFile]:
        """Case-insensitive substring search on file name."""
        q = query.lower().strip()
        return [m for m in self._items.values() if q in m.name.lower()]

    def filter_by_type(self, media_type: str) -> list[MediaFile]:
        """Filter by media type: 'audio' or 'video' (case-insensitive)."""
        return [
            m
            for m in self._items.values()
            if m.get_media_type().lower() == media_type.lower()
        ]

    def filter_by_tag(self, tag: Tag) -> list[MediaFile]:
        return [m for m in self._items.values() if tag in m.tags]

    def filter_by_artist(self, artist: str) -> list[AudioFile]:
        a = artist.lower().strip()
        return [
            m
            for m in self._items.values()
            if isinstance(m, AudioFile) and m.artist.lower() == a
        ]

    def filter_by_album(self, album: str) -> list[AudioFile]:
        al = album.lower().strip()
        return [
            m
            for m in self._items.values()
            if isinstance(m, AudioFile) and m.album.lower() == al
        ]

    # ---------- Tags ----------

    def add_tag(self, file_path: str, tag: Tag) -> None:
        self.get(file_path).add_tag(tag)

    def remove_tag(self, file_path: str, tag: Tag) -> None:
        self.get(file_path).remove_tag(tag)

    # ---------- Stats ----------

    def stats(self) -> dict:
        audio = [m for m in self._items.values() if isinstance(m, AudioFile)]
        video = [m for m in self._items.values() if isinstance(m, VideoFile)]
        total_size = sum(m.size for m in self._items.values())
        return {
            "total": len(self._items),
            "audio": len(audio),
            "video": len(video),
            "total_size_bytes": total_size,
        }

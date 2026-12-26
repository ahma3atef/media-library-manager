"""JSON storage backend."""

import json
from pathlib import Path

from media_library.catalog import Catalog
from media_library.exceptions import StorageError
from media_library.models.media_file import AudioFile, MediaFile, VideoFile
from media_library.models.tag import Tag
from media_library.storage.base import Storage


class JsonStorage(Storage):
    def __init__(self, file_path: str) -> None:
        self.file_path = Path(file_path)

    def save(self, catalog: Catalog) -> None:
        data = {"items": [self._serialize(m) for m in catalog.all()]}
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self.file_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as exc:
            raise StorageError(f"Failed to save catalog: {exc}") from exc

    def load(self) -> Catalog:
        if not self.file_path.exists():
            return Catalog()
        try:
            raw = json.loads(self.file_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageError(f"Failed to load catalog: {exc}") from exc

        catalog = Catalog()
        for item in raw.get("items", []):
            catalog.add(self._deserialize(item))
        return catalog

    # ---------- Helpers ----------

    def _serialize(self, media: MediaFile) -> dict:
        base = {
            "file_path": str(media.file_path),
            "created_at": media.created_at.isoformat(),
            "tags": [t.name for t in media.tags],
            "media_type": media.get_media_type(),
        }
        if isinstance(media, AudioFile):
            base.update(
                {
                    "artist": media.artist,
                    "album": media.album,
                    "duration_seconds": media.duration_seconds,
                }
            )
        elif isinstance(media, VideoFile):
            base.update(
                {
                    "resolution": media.resolution,
                    "duration_seconds": media.duration_seconds,
                }
            )
        return base

    def _deserialize(self, data: dict) -> MediaFile:
        media_type = data.get("media_type")
        if media_type == "Audio":
            media: MediaFile = AudioFile(
                file_path=data["file_path"],
                artist=data.get("artist", "Unknown Artist"),
                album=data.get("album", "Unknown Album"),
                duration_seconds=data.get("duration_seconds", 0.0),
            )
        elif media_type == "Video":
            media = VideoFile(
                file_path=data["file_path"],
                resolution=data.get("resolution", "Unknown"),
                duration_seconds=data.get("duration_seconds", 0.0),
            )
        else:
            raise StorageError(f"Unknown media type: {media_type}")

        for tag_name in data.get("tags", []):
            media.add_tag(Tag(tag_name))
        return media

from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

from media_library.models.tag import Tag


class MediaFile(ABC):
    def __init__(self, file_path: str) -> None:
        self.file_path = Path(file_path)
        self.name = self.file_path.name

        self.size = self.file_path.stat().st_size if self.file_path.exists() else 0

        self.created_at = datetime.now()
        self.tags: set[Tag] = set()

    @abstractmethod
    def get_media_type(self) -> str:
        pass

    def add_tag(self, tag: Tag) -> None:
        self.tags.add(tag)

    def remove_tag(self, tag: Tag) -> None:
        self.tags.discard(tag)

    def __str__(self) -> str:
        return f"{self.name} ({self.get_media_type()})"


class AudioFile(MediaFile):
    def __init__(
        self, file_path: str, artist: str, album: str, duration_seconds: float
    ) -> None:

        super().__init__(file_path)

        self.artist = artist
        self.album = album
        self.duration_seconds = duration_seconds

    def get_media_type(self) -> str:
        return "Audio"


class VideoFile(MediaFile):
    def __init__(
        self, file_path: str, resolution: str, duration_seconds: float
    ) -> None:

        super().__init__(file_path)

        self.resolution = resolution
        self.duration_seconds = duration_seconds

    def get_media_type(self) -> str:
        return "Video"

# ------- Scans a folder and builds MediaFile objects -------

from pathlib import Path

from media_library.models.media_file import AudioFile, MediaFile, VideoFile

AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"}
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"}


class MediaScanner:
    """Walks a directory and creates MediaFile instances for supported files."""

    def __init__(
        self,
        audio_extensions: set[str] | None = None,
        video_extensions: set[str] | None = None,
    ) -> None:
        self.audio_extensions = audio_extensions or AUDIO_EXTENSIONS
        self.video_extensions = video_extensions or VIDEO_EXTENSIONS

    def scan(self, folder_path: str) -> list[MediaFile]:
        """Recursively scan a folder and return a list of MediaFile objects."""
        root = Path(folder_path)

        if not root.exists():
            raise FileNotFoundError(f"Folder does not exist: {folder_path}")

        if not root.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {folder_path}")

        media_files: list[MediaFile] = []

        for file_path in root.rglob("*"):
            if not file_path.is_file():
                continue

            suffix = file_path.suffix.lower()

            if suffix in self.audio_extensions:
                media_files.append(self._build_audio(file_path))
            elif suffix in self.video_extensions:
                media_files.append(self._build_video(file_path))

        return media_files

    def _build_audio(self, file_path: Path) -> AudioFile:
        """Create an AudioFile from a path (metadata placeholders for now)."""
        return AudioFile(
            file_path=str(file_path),
            artist="Unknown Artist",
            album="Unknown Album",
            duration_seconds=0.0,
        )

    def _build_video(self, file_path: Path) -> VideoFile:
        """Create a VideoFile from a path (metadata placeholders for now)."""
        return VideoFile(
            file_path=str(file_path),
            resolution="Unknown",
            duration_seconds=0.0,
        )

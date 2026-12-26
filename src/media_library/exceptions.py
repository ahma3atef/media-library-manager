# ------------ Custom exceptions for the media library -------------


class MediaLibraryError(Exception):
    """Base exception for all media library errors."""


class MediaFileNotFoundError(MediaLibraryError):
    """Raised when a media file does not exist on disk."""


class UnsupportedFormatError(MediaLibraryError):
    """Raised when a file format is not supported."""


class DuplicateMediaError(MediaLibraryError):
    """Raised when trying to add a media file that already exists in the catalog."""


class MediaNotFoundError(MediaLibraryError):
    """Raised when a media file is not found in the catalog."""


class StorageError(MediaLibraryError):
    """Raised when a storage backend fails to read/write data."""

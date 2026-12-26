# ----- Abstract storage interface -----

from abc import ABC, abstractmethod

from media_library.catalog import Catalog


class Storage(ABC):
    """Abstract interface for persisting a Catalog."""

    @abstractmethod
    def save(self, catalog: Catalog) -> None:
        """Persist the catalog."""

    @abstractmethod
    def load(self) -> Catalog:
        """Load the catalog from storage."""

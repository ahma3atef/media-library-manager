class Tag:
    def __init__(self, name: str) -> None:
        if not name.strip():
            raise ValueError("Tag name cannot be empty.")

        self.name = name.strip().lower()

    def __str__(self) -> str:
        return self.name

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Tag):
            return NotImplemented

        return self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)

"""Data models used by the Note Taker application."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, List


@dataclass(slots=True)
class Note:
    """Represents a single note."""

    id: int
    title: str
    content: str
    tags: List[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_row(cls, row: dict) -> "Note":
        return cls(
            id=row["id"],
            title=row["title"],
            content=row["content"],
            tags=normalise_tags(row["tags"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "tags": ",".join(self.tags),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


def normalise_tags(tags: Iterable[str] | str) -> List[str]:
    """Return a sorted list of unique, lowercase tags."""
    if isinstance(tags, str):
        tokens = [token.strip() for token in tags.split(",") if token.strip()]
    else:
        tokens = [token.strip() for token in tags if token.strip()]
    unique = sorted({token.lower() for token in tokens})
    return unique


__all__ = ["Note", "normalise_tags"]

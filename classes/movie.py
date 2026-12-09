from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Movie:
    tmdb_id: int
    title: str
    id: int | None = None
    release_year: int | None = None
    rating: float | None = None
    genres: list[str] = field(default_factory = list)


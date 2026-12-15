from __future__ import annotations
from dataclasses import dataclass, field

#Fileheader
#Define the Movie data model and mapping methods for TMDB JSON and SQLite inserts.



#Represent a movie record with TMDB metadata and optional internal database ID.
@dataclass
class Movie:
    tmdb_id: int
    title: str
    id: int | None = None
    release_date: str | None = None
    rating: float | None = None
    genres: list[int] = field(default_factory=list)

    #Build a Movie instance from a TMDB JSON dictionary, or return None if invalid.
    @classmethod
    def from_json(cls, movie: dict) -> Movie | None:
        tmdb_id = movie.get("id")
        title = (movie.get("title") or "").strip()
        if tmdb_id is None or not title:
            return None

        return cls(
            tmdb_id=int(tmdb_id),
            title=title,
            release_date=movie.get("release_date") or None,
            rating=movie.get("vote_average"),
            genres=movie.get("genre_ids") or [],
        )

    #Convert movie fields to a tuple matching the movies table insert statement.
    def to_db_insert_tuple(self) -> tuple[int, str, str | None, float | None]:
        return (self.tmdb_id, self.title, self.release_date, self.rating)
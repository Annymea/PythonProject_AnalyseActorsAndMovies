from __future__ import annotations
from dataclasses import dataclass, field
import sqlite3

from classes.movie import Movie

#Fileheader
#Define the Actor data model and mapping methods for CSV, SQLite, and TMDB JSON data.



#Represent an actor record with profile metadata, sync state, and related movies.
@dataclass
class Actor:
    name: str
    internal_id: int | None = None
    tmdb_id: int | None = None
    is_synced: bool = False
    image_url: str | None = None
    gender: int | None = None
    biography: str | None = None
    birthdate: str | None = None
    internal_ranking: int | None = None
    movie_ids: list[int] = field(default_factory=list)
    movie_details: list[Movie] = field(default_factory=list)

    #-------------------- CSV & Base DB Mapping --------------------

    #Build an Actor instance from a 2-column CSV row (name, ranking).
    @classmethod
    def from_csv_row(cls, row: list[str]) -> Actor:
        if len(row) != 2:
            raise ValueError(f"Expected 2 columns, got {len(row)}: {row}")

        name = row[0].strip()
        if not name:
            raise ValueError(f"Actor name is empty in row: {row}")

        ranking = int(row[1].strip())
        return cls(name=name, internal_ranking=ranking)

    #Convert base actor fields to a tuple for initial database insertion.
    def to_db_base_insert_tuple(self) -> tuple[str, int | None]:
        return (self.name, self.internal_ranking)

    #Convert a list of Actor instances to base insert tuples.
    @classmethod
    def to_db_base_insert_rows(cls, actors: list[Actor]) -> list[tuple[str, int | None]]:
        return [actor.to_db_base_insert_tuple() for actor in actors]

    #-------------------- Database Read Mapping --------------------

    #Build an Actor instance from a sqlite3.Row returned by an actors query.
    @classmethod
    def from_db_row(cls, row: sqlite3.Row) -> Actor:
        keys = set(row.keys())

        if "actor_id" not in keys or row["actor_id"] is None:
            raise ValueError("Missing required actor_id in db row")

        internal_id = int(row["actor_id"])

        if "name" not in keys or not (row["name"] or "").strip():
            raise ValueError("Actor name is missing or empty in db row")

        name = row["name"].strip()

        return cls(
            name=name,
            internal_id=internal_id,
            tmdb_id=row["tmdb_actor_id"] if "tmdb_actor_id" in keys else None,
            image_url=row["image_url"] if "image_url" in keys else None,
            biography=row["biography"] if "biography" in keys else None,
            birthdate=row["birthdate"] if "birthdate" in keys else None,
            internal_ranking=row["ranking"] if "ranking" in keys else None,
            gender=row["gender"] if "gender" in keys else None,
            is_synced=(
                bool(row["is_synced"])
                if "is_synced" in keys and row["is_synced"] is not None
                else False
            ),
        )

    #-------------------- TMDB JSON Mapping --------------------

    #Populate TMDB ID and portrait path from a TMDB search result dictionary.
    def add_profile_from_json(self, profile: dict) -> Actor:
        self.tmdb_id = profile.get("id")
        profile_path = profile.get("profile_path")
        self.image_url = profile_path if profile_path else None
        return self

    #Populate biography, birthdate, and gender from a TMDB person details dictionary.
    def add_profile_details_from_json(self, profile: dict) -> Actor:
        self.biography = profile.get("biography")
        self.birthdate = profile.get("birthday")
        self.gender = profile.get("gender")
        return self

    #-------------------- Database Update Mapping --------------------

    #Convert TMDB profile fields to a tuple matching the profile update query.
    def to_db_profile_update_tuple(self) -> tuple[int | None, str | None, int | None]:
        return (self.tmdb_id, self.image_url, self.internal_id)

    #Convert biographical detail fields to a tuple matching the details update query.
    def to_db_details_update_tuple(
        self,
    ) -> tuple[str | None, str | None, int | None, int | None]:
        return (self.biography, self.birthdate, self.gender, self.internal_id)
from __future__ import annotations
from dataclasses import dataclass, field
import sqlite3
from classes.movie import Movie 


#todo: create dataclasses with mapper 
#db to class
#json to class
#class to db
#class to json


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
    movie_ids: list[int] = field(default_factory = list)
    movie_details : list[Movie] = field(default_factory = list)
    
    @classmethod
    def from_csv_row(cls, row: list[str]) -> Actor:
        if len(row) != 2:
            raise ValueError(f"Expected 2 columns, got {len(row)}: {row}")

        name = row[0].strip()
        if not name:
            raise ValueError(f"Actor name is empty in row: {row}")

        ranking = int(row[1].strip())
        return cls(name=name, internal_ranking=ranking)


    def to_db_base_insert_tuple(self) -> tuple[str, int | None]:
        return (self.name, self.internal_ranking)
    

    @classmethod
    def to_db_base_insert_rows(cls, actors: list[Actor]) -> list[tuple[str, int | None]]:
        return [actor.to_db_base_insert_tuple() for actor in actors]

    @classmethod
    def from_db_actor_name_and_id(cls, row: tuple[str, int]) -> Actor:
        if len(row) != 2:
            raise ValueError(f"Expected 2 columns, got {len(row)}: {row}")

        name = row[0].strip()
        if not name:
            raise ValueError(f"Actor name is empty in row: {row}")

        id  = row[1]
        return cls(name=name, internal_id=id)

    @classmethod
    def from_db_row(cls, row: sqlite3.Row) -> Actor:
        keys = set(row.keys()) #gives me the name of cols of last sql request

        if "actor_id" not in keys or row["actor_id"] is None:
            raise ValueError("Missing required actor_id in db row")

        internal_id: int = int(row["actor_id"])

        if "name" not in keys or not (row["name"] or "").strip():
            raise ValueError("Actor name is missing or empty in db row")

        name: str = row["name"].strip()



        return cls(
            name=name,
            internal_id = internal_id,
            tmdb_id = row["tmdb_actor_id"] if "tmdb_actor_id" in keys else None,
            image_url = row["image_url"] if "image_url" in keys else None,
            biography = row["biography"] if "biography" in keys else None,
            birthdate = row["birthdate"] if "birthdate" in keys else None,
            internal_ranking = row["ranking"] if "ranking" in keys else None,
            gender = row["gender"] if "gender" in keys else None,
            is_synced = bool(row["is_synced"]) if "is_synced" in keys and row["is_synced"] is not None else False,
        )

   
    def add_profile_from_json(self, profile: dict) -> Actor:
        self.tmdb_id = profile.get("id")
        profile_path = profile.get("profile_path")
        self.image_url = profile_path if profile_path else None
        return self

    def add_profile_details_from_json(self, profile:dict) -> Actor:
        self.biography = profile.get("biography")
        self.birthdate = profile.get("birthday")
        self.gender = profile.get("gender")
        return self

    def to_db_profile_update_tuple(self) -> tuple[int | None, str | None, int | None]:
        return (self.tmdb_id, self.image_url, self.internal_id)

    def to_db_details_update_tuple(self) -> tuple[str | None, str | None, int | None, int | None]:
        return (self.biography, self.birthdate, self.gender, self.internal_id)
import sqlite3
import config
from .sql_queries import sql_get_queries as sql_get
from .sql_queries import sql_import_queries as sql_import
from classes.movie import Movie
from classes.actor import Actor


#Import movie genres into the database using INSERT OR IGNORE so repeated runs stay idempotent.
def import_genres(genres: list[tuple[int, str]]) -> bool:
    if not genres:
        return True

    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            cursor.executemany(
                sql_import.insert_or_ignore_genre,
                genres,
            )
        return True
    except Exception as e:
        print(f"Failed to import genres: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()


def get_actor_by_id(internal_actor_id: int) -> Actor | None:
    conn: sqlite3.Connection | None = None
        
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            result = cursor.execute(
                sql_get.get_actor_by_id,
                [internal_actor_id]
            )
            actor_row = result.fetchone()
        return Actor.from_db_row(actor_row)
    
    except Exception as e:
        print(f"Failed to load actor with id {internal_actor_id}: ", e)
        return None
    
    finally:
        if conn is not None:
            conn.close()



def get_all_actors() -> list[Actor]:
    conn: sqlite3.Connection | None = None
    
    try:
        with sqlite3.connect(config.DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            result = cursor.execute(sql_get.get_all_actor)
            rows = result.fetchall()
            conn.commit()
        return [Actor.from_db_row(row) for row in rows]
    
    except Exception as e:
        print("Failed to load actors from database:", e)
        return []
    
    finally:
        if conn is not None:
            conn.close()

def update_actors_with_profile(actors: list[Actor]) -> bool:
    if not actors:
        return True

    # Nur Schauspieler aktualisieren, die wirklich eine internal_id und tmdb_id haben
    valid_actors = [
        actor for actor in actors
        if actor.internal_id is not None and actor.tmdb_id is not None
    ]
    if not valid_actors:
        return True

    rows_to_update = [actor.to_db_profile_update_tuple() for actor in valid_actors]
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(sql_import.update_actor_profile, rows_to_update)
        return True
    except Exception as e:
        print("Failed to update actor profiles in database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()


def update_actors_with_details(actors: list[Actor]) -> bool:
    if not actors:
        return True

    # Nur Schauspieler aktualisieren, die wirklich eine internal_id und tmdb_id haben
    valid_actors = [
        actor for actor in actors
        if actor.internal_id is not None and actor.tmdb_id is not None
    ]
    if not valid_actors:
        return True

    rows_to_update = [actor.to_db_details_update_tuple() for actor in valid_actors]
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(sql_import.update_actor_details, rows_to_update)
        return True
    except Exception as e:
        print("Failed to update actor details in database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()

def import_movies(movies: list[Movie]) -> list[int]:
    if not movies: return []

    movie_ids: list[int] = []
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            for movie in movies:
                internal_id = cursor.execute(
                    sql_import.insert_or_ignore_movie_returning,
                    movie.to_db_insert_tuple(),
                ).fetchone()

                if internal_id is None:
                    internal_id = cursor.execute(
                        sql_get.get_movie_id_by_tmdb_id,
                        (movie.tmdb_id,),
                    ).fetchone()

                if internal_id is not None:
                    internal_movie_id = int(internal_id[0])
                    movie.id = internal_movie_id
                    movie_ids.append(internal_movie_id)

        return movie_ids
    except Exception as e:
        print("Failed to import movies into database:", e)
        return []
    finally:
        if conn is not None:
            conn.close()



def link_actor_movies(actor_id: int, movie_ids: list[int]) -> bool:
    if not movie_ids:
        return True

    rows = [(actor_id, movie_id) for movie_id in movie_ids]
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(sql_import.insert_or_ignore_actor_movie, rows)
        return True
    except Exception as e:
        print("Failed to link actor and movies in database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()

def link_movie_genres(movies: list[Movie]) -> bool:
    if not movies:
        return True

    link_rows: list[tuple[int, int]] = []
    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()

            for movie in movies:
                if movie.id is None or not movie.genres:
                    continue

                for tmdb_genre_id in movie.genres:
                    row = cursor.execute(
                        sql_get.get_genre_id_by_tmdb_id,
                        (tmdb_genre_id,),
                    ).fetchone()

                    if row is not None:
                        internal_genre_id = int(row[0])
                        link_rows.append((movie.id, internal_genre_id))

            if link_rows:
                conn.executemany(sql_import.insert_or_ignore_movie_genre, link_rows)

        return True
    except Exception as e:
        print("Failed to link movies and genres in database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()

def mark_actor_as_synced(actor_id: int) -> bool:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.execute(sql_import.mark_actor_as_synced, (actor_id,))
        return True
    except Exception as e:
        print(f"Failed to mark actor_id={actor_id} as synced: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()



def import_genres(genres_by_tmdb_id: list[tuple[int, str]]) -> bool:
    if not genres_by_tmdb_id:
        return True

    conn: sqlite3.Connection | None = None

    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(sql_import.insert_or_ignore_genre, genres_by_tmdb_id)
        return True
    except Exception as e:
        print("Failed to import genres into database:", e)
        return False
    finally:
        if conn is not None:
            conn.close()


def import_actor_awards(actor_id: int, awards: list[dict]) -> bool:
    if not awards:
        return True

    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            for item in awards:
                award_name = (item.get("award_name") or "").strip()
                if not award_name:
                    continue

                year = item.get("year")
                work_title = (item.get("work_title") or "").strip()

                movie_id: int | None = None
                if work_title:
                    movie_row = cursor.execute(
                        "SELECT movie_id FROM movies WHERE LOWER(title) = LOWER(?) LIMIT 1;",
                        (work_title,),
                    ).fetchone()
                    if movie_row is not None:
                        movie_id = int(movie_row[0])

                cursor.execute(
                    sql_import.insert_award_if_not_exists,
                    (
                        actor_id,
                        movie_id,
                        award_name,
                        year,
                        actor_id,
                        award_name,
                        year,
                        year,
                    ),
                )
        return True
    except Exception as e:
        print(f"Failed to import awards for actor_id={actor_id}: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()
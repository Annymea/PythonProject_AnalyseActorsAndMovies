import sqlite3

import config
from classes.movie import Movie
from database.sql_queries import lookup_queries, import_queries

#Fileheader
#Import genres and movies and persist actor-movie and movie-genre links in SQLite.



#Import movie genres into the database using INSERT OR IGNORE for idempotency.
def import_genres(genres_by_tmdb_id: list[tuple[int, str]]) -> bool:
    if not genres_by_tmdb_id:
        return True

    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(import_queries.insert_or_ignore_genre, genres_by_tmdb_id)
        return True
    except Exception as e:
        print(f"Failed to import genres into database: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()




#Insert movies into the database, attach internal IDs, and return their IDs.
def import_movies(movies: list[Movie]) -> list[int]:
    if not movies:
        return []

    movie_ids: list[int] = []
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            cursor = conn.cursor()
            for movie in movies:
                row = cursor.execute(
                    import_queries.insert_or_ignore_movie_returning,
                    movie.to_db_insert_tuple(),
                ).fetchone()

                if row is None:
                    row = cursor.execute(
                        lookup_queries.get_movie_id_by_tmdb_id,
                        (movie.tmdb_id,),
                    ).fetchone()

                if row is not None:
                    internal_movie_id = int(row[0])
                    movie.id = internal_movie_id
                    movie_ids.append(internal_movie_id)

        return movie_ids
    except Exception as e:
        print(f"Failed to import movies into database: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


#Link an actor to a list of internal movie IDs in the actor_movie join table.
def link_actor_movies(actor_id: int, movie_ids: list[int]) -> bool:
    if not movie_ids:
        return True

    rows = [(actor_id, movie_id) for movie_id in movie_ids]
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        with conn:
            conn.executemany(import_queries.insert_or_ignore_actor_movie, rows)
        return True
    except Exception as e:
        print(f"Failed to link actor and movies in database: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()




#Link imported movies to their mapped internal genre IDs in movie_genre.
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
                        lookup_queries.get_genre_id_by_tmdb_id,
                        (tmdb_genre_id,),
                    ).fetchone()
                    if row is not None:
                        link_rows.append((movie.id, int(row[0])))

            if link_rows:
                conn.executemany(import_queries.insert_or_ignore_movie_genre, link_rows)

        return True
    except Exception as e:
        print(f"Failed to link movies and genres in database: {e}")
        return False
    finally:
        if conn is not None:
            conn.close()

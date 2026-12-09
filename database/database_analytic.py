import sqlite3
import config
from . import sql_analytics_queries as sql_analytic
from classes.movie import Movie


def get_actor_average_rating(actor_id: int) -> float | None:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        row = conn.execute(
            sql_analytic.get_average_rating_of_actor, 
            (actor_id,)
        ).fetchone()
        if row is None or row[0] is None:
            return None
        return round(float(row[0]), 2)
    except Exception as e:
        print(f"Failed to calculate average rating for actor_id={actor_id}: {e}")
        return None
    finally:
        if conn is not None:
            conn.close()


def get_actor_top_movies(actor_id: int, limit: int = 5) -> list[Movie]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            sql_analytic.get_top_movies_of_actor,
            (actor_id, limit),
        ).fetchall()

        top_movies: list[Movie] = []
        for row in rows:
            tmdb_id: int = int(row["tmdb_movie_id"])
            movie: Movie = Movie(
                tmdb_id = tmdb_id,
                title = row["title"],
                id = int(row["movie_id"]) if row["movie_id"] is not None else None,
                release_date = row["release_date"],
                rating = float(row["rating"]) if row["rating"] is not None else None,
            )
            top_movies.append(movie)

        return top_movies
    except Exception as e:
        print(f"Failed to load top movies for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()
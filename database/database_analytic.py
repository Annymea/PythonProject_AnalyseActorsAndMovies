import sqlite3
import config
from .sql_queries import sql_analytics_queries as sql_analytic
from classes.movie import Movie
from dataclasses import dataclass, field

@dataclass
class TopMovieResult:
    movie: Movie
    genres: list[str] = field(default_factory=list)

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


def get_actor_top_movies(actor_id: int, limit: int = 5) -> list[TopMovieResult]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            sql_analytic.get_top_movies_of_actor,
            (actor_id, limit),
        ).fetchall()

        top_movies: list[TopMovieResult] = []
        for row in rows:
            tmdb_id: int = int(row["tmdb_movie_id"])
            movie: Movie = Movie(
                tmdb_id=tmdb_id,
                title=row["title"],
                id=int(row["movie_id"]) if row["movie_id"] is not None else None,
                release_date=row["release_date"],
                rating=float(row["rating"]) if row["rating"] is not None else None,
            )
            raw_genres = row["genres"] if "genres" in row.keys() and row["genres"] else ""
            genre_names = [g.strip() for g in str(raw_genres).split(",") if g.strip()]
            top_movies.append(TopMovieResult(movie=movie, genres=genre_names))

        return top_movies
    except Exception as e:
        print(f"Failed to load top movies for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


def get_actor_all_movies(actor_id: int) -> list[Movie]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            sql_analytic.get_all_movies_of_actor,
            (actor_id,),
        ).fetchall()

        movies: list[Movie] = []
        for row in rows:
            movies.append(
                Movie(
                    tmdb_id=int(row["tmdb_movie_id"]),
                    title=row["title"],
                    id=int(row["movie_id"]) if row["movie_id"] is not None else None,
                    release_date=row["release_date"],
                    rating=float(row["rating"]) if row["rating"] is not None else None,
                )
            )
        return movies
    except Exception as e:
        print(f"Failed to load all movies for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


def get_actor_genre_counts(actor_id: int) -> list[tuple[str, int]]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        rows = conn.execute(
            sql_analytic.get_genre_counts_of_actor,
            (actor_id,),
        ).fetchall()
        return [(str(row[0]), int(row[1])) for row in rows if row[0]]
    except Exception as e:
        print(f"Failed to load genre counts for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()


def get_actor_yearly_average_ratings(actor_id: int) -> list[tuple[str, float, int]]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        rows = conn.execute(
            sql_analytic.get_yearly_average_rating_of_actor,
            (actor_id,),
        ).fetchall()

        result: list[tuple[str, float, int]] = []
        for row in rows:
            if row[0] is not None and row[1] is not None:
                year = str(row[0])
                avg_val = round(float(row[1]), 2)
                count_val = int(row[2]) if row[2] is not None else 0
                result.append((year, avg_val, count_val))
        return result
    except Exception as e:
        print(f"Failed to load yearly average ratings for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()



def get_actor_awards(actor_id: int) -> list[tuple[str, int | None, str | None]]:
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(config.DB_PATH)
        rows = conn.execute(
            sql_analytic.get_awards_of_actor,
            (actor_id,),
        ).fetchall()

        result: list[tuple[str, int | None, str | None]] = []
        for row in rows:
            award_name = str(row[1])
            year = int(row[2]) if row[2] is not None else None
            movie_title = str(row[3]) if row[3] is not None else None
            result.append((award_name, year, movie_title))
        return result
    except Exception as e:
        print(f"Failed to load awards for actor_id={actor_id}: {e}")
        return []
    finally:
        if conn is not None:
            conn.close()